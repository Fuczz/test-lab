"""Lop kiem soat: ma nguon (khong phai LLM) quyet dinh dieu gi duoc phep xay ra."""
import json
import sys
from pathlib import Path

from tools import LOGS, SERVICES


def decide(action, service):
    """auto | approve | deny. Hanh dong hoac service khong co trong danh sach thi bi chan."""
    known = json.loads(SERVICES.read_text(encoding="utf-8"))
    if service not in known and action != "escalate":
        return "deny"
    return json.loads(Path("policy.json").read_text(encoding="utf-8")).get(action, "deny")


def execute(action, service):
    if action == "no_action":
        return "Không cần thay đổi hạ tầng."
    if action == "escalate":
        return "Không thay đổi hạ tầng, chuyển cho người trực xử lý."
    data = json.loads(SERVICES.read_text(encoding="utf-8"))
    s = data[service]
    if action == "rollback":
        s["version"], s["previous_version"] = s["previous_version"], s["version"]
    elif action == "scale_out":
        s["replicas"] += 1
    elif action != "restart_service":
        raise ValueError(f"Chua ho tro: {action}")
    s.update(status="healthy", cpu_percent=30, memory_percent=40, error_rate_percent=0.1)
    SERVICES.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with LOGS.open("a", encoding="utf-8") as f:
        f.write(f"10:00:00 {service} INFO  {action} done, service recovered\n")
    return f"Đã chạy `{action}` trên `{service}`. Trạng thái mới: healthy."


if __name__ == "__main__":                  # chay khi nguoi dung gan nhan approved
    pending = Path(f"pending/{int(sys.argv[1])}.json")
    if not pending.exists():
        text = "Không có đề xuất nào đang chờ duyệt cho Issue này."
    else:
        p = json.loads(pending.read_text(encoding="utf-8"))
        ok = decide(p["action"], p["service"]) == "approve"     # kiem tra lai policy
        text = execute(p["action"], p["service"]) if ok else "Policy đã thay đổi, từ chối thực thi."
        pending.unlink()
    Path("result.md").write_text(f"### Kết quả thực thi\n{text}\n", encoding="utf-8")
