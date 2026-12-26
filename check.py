"""Tu cham 3 TODO. Chay offline, khong ton quota."""
import sys
from pathlib import Path

from executor import decide
from tools import search_logs


def todo1():
    a, b = search_logs("payment-api", "error"), search_logs("search-api")
    return len(a) == 3 and all("payment-api" in x for x in a) and len(b) == 2


def todo2():
    text = Path("prompt.md").read_text(encoding="utf-8")
    return "TODO" not in text and len(text) > 200 and "propose_action" in text


def todo3():
    want = {"no_action": "auto", "restart_service": "auto", "rollback": "approve",
            "scale_out": "approve", "delete_database": "deny"}
    return all(decide(a, "payment-api") == v for a, v in want.items())


failed = 0
for name, test in [("TODO 1 search_logs", todo1), ("TODO 2 prompt.md", todo2), ("TODO 3 policy.json", todo3)]:
    try:
        ok = test()
    except Exception as e:
        ok = False
        print("  loi:", type(e).__name__, e)
    print("PASS" if ok else "FAIL", name)
    failed += not ok
sys.exit(1 if failed else 0)
