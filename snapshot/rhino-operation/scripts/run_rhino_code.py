#!/usr/bin/env python3
"""Explicit local Rhino adapter wrapper; compact output, full receipt on disk."""
import argparse
import importlib.util
import json
from pathlib import Path


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--control', type=Path,
                    default=Path(__file__).resolve().parents[2] / 'rhino9-official-guide/scripts/control.py',
                    help='Rhino 9 control adapter')
    ap.add_argument('--instance', required=True, help='Freshly discovered pipeId')
    ap.add_argument('--document', required=True, type=int)
    ap.add_argument('--code', required=True, type=Path, help='Rhino Python code; assign JSON-compatible result')
    ap.add_argument('--request-id', required=True, help='Unique task ID; reuse only for exact replay')
    ap.add_argument('--receipt', required=True, type=Path, help='New local output path for full receipt')
    ap.add_argument('--timeout', type=float, default=45)
    args = ap.parse_args()
    if args.receipt.exists():
        ap.error('Receipt exists: read it and query original status; do not overwrite')
    if not args.receipt.parent.is_dir():
        ap.error('Receipt parent directory must already exist')
    spec = importlib.util.spec_from_file_location('rhino_control', args.control)
    control = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(control)
    if not any(item.get("pipeId") == args.instance and
               str(item.get("processVersion", "")).split(".")[0] == "9"
               for item in control.discover()):
        ap.error("Target must be a discoverable Rhino 9 instance")
    reply = control.invoke(args.instance,
                           {'action': 'python', 'document_serial': args.document, 'code': args.code.read_text()},
                           args.request_id, timeout=args.timeout, allow_python=True)
    with args.receipt.open('x') as out:
        json.dump(reply, out, ensure_ascii=False, indent=2)
    summary = {k: v for k, v in reply.items() if k != 'data'}
    data = reply.get('data', {})
    summary['result'] = data.get('result', data)
    summary['full_receipt'] = str(args.receipt)
    print(json.dumps(summary, ensure_ascii=False)[:20000])
    return 0 if reply.get('status') == 'completed' else 1


if __name__ == '__main__':
    raise SystemExit(main())
