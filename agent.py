"""Vong lap agent: suy nghi -> goi cong cu -> quan sat -> ... -> de xuat."""
import json
import os
from pathlib import Path

from brain import GeminiBrain, OfflineBrain
from executor import decide, execute
from tools import FUNCTIONS

MAX_TURNS = 6


def run(brain):
    results, trace = [], []
    for _ in range(MAX_TURNS):
        calls = brain.next(results)
        if not calls:
            break
        results = []
        for call_id, name, args in calls:
            trace.append(f"{name}({json.dumps(args, ensure_ascii=False)})")
            if name == "propose_action":
                return args, trace
            try:
                output = FUNCTIONS[name](**args)
            except Exception as e:          # tra loi ve cho agent tu sua, khong lam sap workflow
                output = {"error": str(e)}
            results.append((call_id, name, output))
    return {"service": "khong ro", "action": "escalate", "evidence": "Không có",
            "root_cause": f"Agent không kết luận được trong {MAX_TURNS} lượt"}, trace


def main():
    number = int(os.environ["ISSUE_NUMBER"])
    issue = f"{os.environ['ISSUE_TITLE']}\n{os.getenv('ISSUE_BODY', '')}"[:4000]
    system = Path("prompt.md").read_text(encoding="utf-8")
    try:
        brain = GeminiBrain(system, issue) if os.getenv("GEMINI_API_KEY") else OfflineBrain(system, issue)
        plan, trace = run(brain)
    except Exception as e:
        print("Gemini loi, chuyen sang offline:", type(e).__name__, str(e)[:300])
        brain = OfflineBrain(system, issue)
        plan, trace = run(brain)

    action, service = plan.get("action", "escalate"), plan.get("service", "khong ro")
    verdict = decide(action, service)
    if verdict == "auto":
        outcome = "**Tự động thực thi.** " + execute(action, service)
    elif verdict == "approve":
        Path("pending").mkdir(exist_ok=True)
        Path(f"pending/{number}.json").write_text(json.dumps({"action": action, "service": service}), encoding="utf-8")
        outcome = "**Chờ người duyệt.** Gắn nhãn `approved` vào Issue này để thực thi."
    else:
        outcome = "**Bị chặn.** Hành động không có trong policy.json."

    steps = "\n".join(f"{i}. `{t}`" for i, t in enumerate(trace, 1))
    Path("result.md").write_text(
        f"### Báo cáo của AI Agent\n"
        f"- **Dịch vụ:** {service}\n- **Nguyên nhân:** {plan.get('root_cause')}\n"
        f"- **Bằng chứng:** {plan.get('evidence')}\n- **Đề xuất:** `{action}`\n\n{outcome}\n\n"
        f"<details><summary>Các bước agent đã đi</summary>\n\n{steps}\n\nBộ não: {brain.model}\n</details>\n",
        encoding="utf-8")


if __name__ == "__main__":
    main()
