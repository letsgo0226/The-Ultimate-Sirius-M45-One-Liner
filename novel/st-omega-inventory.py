"""Read-only, bounded ST-Omega manuscript inventory. No semantic generation."""
import argparse
import json
import re
import time
from pathlib import Path

def scan(root):
    gaps = []
    total = 0
    for i in range(1, 51):
        p = root / "chapters" / f"chapter-{i:03}.md"
        s = p.read_text(encoding="utf-8") if p.exists() else ""
        n = len(re.findall(r"[\u3400-\u9fff]", "\n".join(
            line for line in s.splitlines() if not line.startswith("#"))))
        total += n
        if n < 2000:
            gaps.append({"chapter": i, "missing_han": 2000-n})
    return {"han": total, "gaps": gaps, "reviewed": False,
            "status": "blocked_no_generator" if gaps else "review_pending"}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", type=Path, default=Path(__file__).parent)
    p.add_argument("--ticks", type=int, default=1)
    a = p.parse_args()
    if not 1 <= a.ticks <= 300:
        p.error("ticks must be 1..300")
    for i in range(a.ticks):
        state = scan(a.root)
        print(json.dumps(state), flush=True)
        if not state["gaps"] or i+1 == a.ticks:
            break
        time.sleep(1)

if __name__ == "__main__":
    main()
