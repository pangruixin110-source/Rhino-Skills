#!/usr/bin/env python3
"""Local RhinoCode adapter. Structured receipts, per-instance lock, replay protection."""
import argparse
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile
import time
import uuid

RHINOCODE = os.environ.get('RHINOCODE', '/Applications/Rhino 9.app/Contents/Resources/bin/rhinocode')
STATE = Path(os.environ.get('RHINO_CONTROL_STATE', str(Path.home() / 'Library/Application Support/RhinoGrasshopperControl/state')))
RUNTIME = Path(__file__).with_name('runtime.py').resolve()
READ_ACTIONS = {'documents', 'inspect'}
ACTIONS = READ_ACTIONS | {'macro', 'create_circle', 'save_copy', 'python', 'gh_documents', 'gh_search', 'gh_open',
    'gh_create', 'gh_inspect', 'gh_add_slider', 'gh_add_component', 'gh_connect', 'gh_set_slider',
    'gh_solve', 'gh_output', 'gh_save', 'gh_bake'}


def initialize():
    STATE.mkdir(mode=0o700, parents=True, exist_ok=True)
    if STATE.is_symlink() or STATE.stat().st_uid != os.getuid():
        raise RuntimeError('State directory must be owned by current user and not a symlink')
    STATE.chmod(0o700)


def rhino_environment():
    env = os.environ.copy()
    # MCP stdio and SSH often omit TMPDIR. Rhino's macOS named pipe discovery uses it.
    if sys.platform == 'darwin' and not env.get('TMPDIR'):
        value = subprocess.run(['/usr/bin/getconf', 'DARWIN_USER_TEMP_DIR'],
                               capture_output=True, text=True, timeout=5)
        if value.returncode or not value.stdout.strip():
            raise RuntimeError('Cannot resolve macOS per-user temp directory for RhinoCode')
        env['TMPDIR'] = value.stdout.strip()
    return env


def discover():
    process = subprocess.run([RHINOCODE, 'list', '--json'], capture_output=True, text=True, timeout=20, env=rhino_environment())
    if process.returncode:
        raise RuntimeError(process.stderr or process.stdout or 'RhinoCode discovery failed')
    return [
        instance for instance in json.loads(process.stdout)
        if str(instance.get('processVersion', '')).split('.')[0] == '9'
    ]


def identifier(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,100}', value):
        raise ValueError('Use 1-100 ASCII letters, digits, hyphens or underscores for IDs')
    return value


def paths(instance, request_id):
    initialize()
    root = STATE / identifier(instance)
    root.mkdir(mode=0o700, exist_ok=True)
    folder = root / identifier(request_id)
    return root, folder


def status(instance, request_id):
    root, folder = paths(instance, request_id)
    response = folder / 'response.json'
    if response.is_file():
        return json.loads(response.read_text())
    if (folder / 'request.json').is_file():
        return {'request_id': request_id, 'status': 'unknown',
                'message': 'Submitted but no receipt. Do not retry mutation under a new ID; inspect Rhino first.'}
    return {'request_id': request_id, 'status': 'not_found'}


def invoke(instance, payload, request_id=None, timeout=45, allow_python=False):
    if not isinstance(payload, dict) or payload.get('action') not in ACTIONS:
        raise ValueError('Unsupported or missing action')
    if payload['action'] == 'python' and not allow_python:
        raise ValueError('Arbitrary Python requires --allow-python or RHINO_CONTROL_ALLOW_PYTHON=1')
    request_id = identifier(request_id or str(uuid.uuid4()))
    root, folder = paths(instance, request_id)
    # Request includes exact payload, plus a driver-owned id. Never interpolate it into a shell.
    request = {**payload, 'request_id': request_id}
    serialized = json.dumps(request, sort_keys=True, ensure_ascii=False, allow_nan=False)
    with (root / 'lock').open('a') as lock:
        deadline = time.monotonic() + timeout
        while True:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() >= deadline:
                    return {'request_id': request_id, 'status': 'not_submitted', 'message': 'Instance is busy'}
                time.sleep(.1)
        old_request = folder / 'request.json'
        if old_request.exists():
            if old_request.read_text() != serialized:
                raise ValueError('Request ID already used with a different payload')
            return status(instance, request_id)
        pending = root / 'inflight.json'
        if pending.exists():
            previous = json.loads(pending.read_text())
            previous_status = status(instance, previous['request_id'])
            if previous_status['status'] not in ('completed', 'failed'):
                return {'request_id': request_id, 'status': 'not_submitted',
                        'blocking_request_id': previous['request_id'],
                        'message': 'Earlier request has no receipt; inspect its status before further tasks'}
        instances = discover()
        matching = [item for item in instances if item['pipeId'] == instance]
        if not matching:
            raise ValueError('Instance no longer discoverable')
        if not matching[0].get('activeDoc') or matching[0].get('activeViewport') is None:
            # A script server exists on the welcome screen, but it cannot execute document scripts.
            raise RuntimeError('Rhino has no ready model viewport. Create/open a model first.')
        folder.mkdir(mode=0o700)
        old_request.write_text(serialized)
        pending.write_text(json.dumps({'request_id': request_id}))
        response = folder / 'response.json'
        # Some RhinoCode builds reject script paths containing spaces,
        # even when passed as a single argv item. Stage only the driver at a space-free path.
        staging = Path('/tmp') / ('rhino-control-stage-'+str(os.getuid()))
        staging.mkdir(mode=0o700, exist_ok=True)
        if staging.is_symlink() or staging.stat().st_uid != os.getuid():
            raise RuntimeError('Unsafe staging directory')
        staging.chmod(0o700)
        driver = staging / (identifier(instance)+'-'+request_id+'.py')
        driver.write_text('#! python 3\nfrom pathlib import Path\n'
                          + 'namespace = {}\n'
                          + 'exec(compile(Path('+repr(str(RUNTIME))+').read_text(), '+repr(str(RUNTIME))+', "exec"), namespace)\n'
                          + 'namespace["run_request"]('+repr(str(old_request))+', '+repr(str(response))+')\n')
        with (folder / 'cli.log').open('w') as log:
            process = subprocess.Popen([RHINOCODE, '--rhino', instance, 'script', str(driver)],
                                       stdout=log, stderr=subprocess.STDOUT, env=rhino_environment())
            while not response.exists() and time.monotonic() < deadline:
                if process.poll() is not None:
                    log.flush()
                    diagnostic = (folder / 'cli.log').read_text()
                    if 'Usage:' in diagnostic and 'rhinocode script <PATH>' in diagnostic:
                        response.write_text(json.dumps({'request_id': request_id, 'action': payload['action'],
                            'status': 'failed', 'error': 'CLI_ARGUMENT_REJECTED',
                            'message': 'RhinoCode printed script usage instead of accepting the driver path.'}))
                        break
                time.sleep(.1)
            if process.poll() is None:
                # Killing the CLI transport does not cancel the already submitted Rhino script.
                process.terminate()
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
        if response.exists():
            return status(instance, request_id)
        return {'request_id': request_id, 'status': 'unknown',
                'message': 'No Rhino receipt before timeout. Status must be reconciled; do not resubmit mutations.',
                'receipt': str(response), 'cli_log': str(folder / 'cli.log')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('discover')
    call = sub.add_parser('call')
    call.add_argument('--instance', required=True)
    call.add_argument('--request', required=True, help='JSON request file, or - for stdin')
    call.add_argument('--request-id')
    call.add_argument('--timeout', type=float, default=45)
    call.add_argument('--allow-python', action='store_true')
    stat = sub.add_parser('status')
    stat.add_argument('--instance', required=True)
    stat.add_argument('--request-id', required=True)
    parser.add_argument('--ssh', help='Existing SSH host alias; never enables SSH or disables host-key checks')
    parser.add_argument('--remote-control', help='Absolute path to control.py on the target Mac')
    args = parser.parse_args()
    if args.ssh:
        if not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.@:-]*', args.ssh):
            parser.error('Invalid SSH host alias')
        if not args.remote_control or not args.remote_control.startswith('/'):
            parser.error('--remote-control must be an absolute target path')
        remote = ['python3', args.remote_control, args.command]
        source = None
        if args.command == 'call':
            remote += ['--instance', args.instance, '--request', '-', '--timeout', str(args.timeout)]
            if args.request_id:
                remote += ['--request-id', args.request_id]
            if args.allow_python:
                remote += ['--allow-python']
            source = sys.stdin.read() if args.request == '-' else Path(args.request).read_text()
        if args.command == 'status':
            remote += ['--instance', args.instance, '--request-id', args.request_id]
        # SSH invokes a remote shell: quote each argument, including paths with spaces.
        process = subprocess.run(['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=10',
                                  args.ssh, shlex.join(remote)], input=source, text=True,
                                 timeout=getattr(args, 'timeout', 45)+25)
        return process.returncode
    try:
        if args.command == 'discover':
            result = discover()
        elif args.command == 'status':
            result = status(args.instance, args.request_id)
        else:
            source = sys.stdin.read() if args.request == '-' else Path(args.request).read_text()
            result = invoke(args.instance, json.loads(source), args.request_id, args.timeout, args.allow_python)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        if isinstance(result, dict) and result.get('status') in ('failed', 'unknown', 'not_submitted'):
            return 1
        return 0
    except Exception as exc:
        print(json.dumps({'status': 'failed', 'error': type(exc).__name__, 'message': str(exc)}, ensure_ascii=False))
        return 1


if __name__ == '__main__':
    sys.exit(main())
