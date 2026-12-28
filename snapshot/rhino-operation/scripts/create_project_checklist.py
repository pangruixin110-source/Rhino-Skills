#!/usr/bin/env python3
"""Create a task-specific Rhino project checklist from an evidence-backed JSON brief.

Does not open Rhino, send files, or overwrite an existing checklist.
"""
import argparse
import datetime
import hashlib
import json
from pathlib import Path


def create(project, brief, root):
    if not project.strip() or project in ('.', '..') or any(c in project for c in '/\\\x00\n\r'):
        raise ValueError('Use one actual project directory name, without path components')
    if brief.get('project_name') != project:
        raise ValueError('Brief project_name must match the resolved project name')
    sections = brief.get('sections')
    if not isinstance(sections, list) or not sections:
        raise ValueError('Provide task-specific sections with known facts and uncertainties')
    for section in sections:
        if not isinstance(section.get('title'), str) or not section['title'].strip():
            raise ValueError('Each section needs a title')
        if not isinstance(section.get('body'), str) or not section['body'].strip():
            raise ValueError('Each section needs evidence-backed content')
    folder = Path(root).expanduser() / project
    path = folder / (project + '-建模清单.md')
    # Any existing canonical checklist wins; never create a second template beside it.
    existing = sorted(folder.glob('*建模清单.md')) if folder.exists() else []
    if existing:
        return {'status': 'existing', 'paths': [str(p) for p in existing],
                'next': 'Read existing checklist and merge current changes with a dated log'}
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=8))).date().isoformat()
    text = ['# ' + project + '｜建模清单', '',
            '清单版本：1.0 · 更新日期：' + today + '。仅用于本项目。', '',
            brief.get('status', '记录已知要求与待核内容；尚未执行的检查不得标成通过。'), '']
    files = brief.get('baseline_files', [])
    if files:
        text += ['## 当前文件与接续入口', '']
        for item in files:
            p = Path(item['path']).expanduser()
            label = item.get('role', '参考文件')
            text.append('- ' + label + '：`' + str(p) + '`')
            if p.is_file():
                digest = hashlib.sha256()
                with p.open('rb') as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                        digest.update(chunk)
                text.append('  大小：' + str(p.stat().st_size) + ' bytes；SHA-256：`' + digest.hexdigest() + '`。')
            else:
                text.append('  状态：未找到；不得将此路径当作已验证成果。')
        text.append('')
    for section in sections:
        text += ['## ' + section['title'], '', section['body'].strip(), '']
    text += ['## 清单维护记录', '', '- ' + today + ' v1.0：根据本项目任务与可核验产物创建；后续修改先读此清单，更新现行值并追加替代关系。', '']
    folder.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf-8') as stream:
        stream.write('\n'.join(text))
    return {'status': 'created', 'path': str(path)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True)
    parser.add_argument('--brief', type=Path, required=True)
    parser.add_argument('--root', type=Path, default=Path.home() / 'Desktop/rhino建模文件')
    args = parser.parse_args()
    result = create(args.project, json.loads(args.brief.read_text(encoding='utf-8')), args.root)
    print(json.dumps(result, ensure_ascii=False))


if __name__ == '__main__':
    main()
