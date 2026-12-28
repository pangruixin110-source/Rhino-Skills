"""Record a real task once and create a review at the third run."""
import argparse
import json
import os
import re
import sqlite3
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["record", "status"])
    parser.add_argument("--trial", required=True)
    parser.add_argument("--id")
    parser.add_argument("--outcome", choices=["passed", "partial", "failed"])
    parser.add_argument("--evidence", type=Path)
    parser.add_argument("--notes")
    a = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", a.trial):
        parser.error("Invalid trial name")
    if a.action == "record" and not (
        a.id and a.outcome and a.notes and a.evidence and a.evidence.is_absolute() and a.evidence.exists()
    ):
        parser.error("A run requires an ID, outcome, notes and existing absolute evidence path")
    home = Path(os.environ.get("SKILL_TRIAL_STATE_DIR", Path.home()/".codex/skill-trials"))
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    summary = home/f"{a.trial}-first-three.md"
    db = sqlite3.connect(home/"runs.sqlite3")
    db.execute("""CREATE TABLE IF NOT EXISTS runs (
        seq INTEGER PRIMARY KEY, trial TEXT, task TEXT, outcome TEXT, evidence TEXT,
        notes TEXT, recorded TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(trial, task))""")
    created = False
    with db:
        db.execute("BEGIN IMMEDIATE")
        if a.action == "record":
            db.execute("INSERT OR IGNORE INTO runs(trial,task,outcome,evidence,notes) VALUES(?,?,?,?,?)",
                       (a.trial, a.id, a.outcome, str(a.evidence), a.notes))
        rows = db.execute("SELECT task,outcome,evidence,notes,recorded FROM runs WHERE trial=? ORDER BY seq",
                          (a.trial,)).fetchall()
        if len(rows) >= 3 and not summary.exists():
            body = [f"# {a.trial} 前三次实跑总结", ""]
            for i, (task, outcome, evidence, notes, recorded) in enumerate(rows[:3], 1):
                body.extend([f"## 第 {i} 次", "", f"- 任务 {task}，{outcome}，{recorded} UTC",
                             f"- 证据 {evidence}", f"- 记录 {notes}", ""])
            body.extend(["## 综合判断", "", "待补充收益、误报漏报、用户反馈及按模块合入建议。", "",
                         "合入状态：待用户决定。", ""])
            summary.write_text("\n".join(body))
            created = True
    print(json.dumps(dict(trial=a.trial, runs=len(rows), review_due=len(rows)>=3,
                          summary=str(summary) if len(rows)>=3 else None, created=created), ensure_ascii=False))


if __name__ == "__main__":
    main()
