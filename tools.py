"""Cong cu ma agent duoc phep goi. Agent chi DOC; viec thay doi nam o executor.py."""
import json
from pathlib import Path

SERVICES = Path("data/services.json")
LOGS = Path("data/logs.txt")
NAMES = ["checkout-api", "payment-api", "search-api", "report-api"]


def get_metrics(service):
    return json.loads(SERVICES.read_text(encoding="utf-8")).get(service, {"error": "khong co service nay"})


def search_logs(service, keyword=""):
    # TODO 1: tra ve toi da 20 dong log cuoi cung cua `service` co chua `keyword`
    lines = LOGS.read_text(encoding="utf-8").splitlines()
    return [x for x in lines if f" {service} " in x and keyword.lower() in x.lower()][-20:]


def read_runbook():
    return Path("runbook.md").read_text(encoding="utf-8")


def _declare(name, description, required=(), **props):
    return {"type": "function", "name": name, "description": description,
            "parameters": {"type": "object", "properties": props, "required": list(required)}}


_SERVICE = {"type": "string", "enum": NAMES}
_TEXT = {"type": "string"}

DECLARATIONS = [
    _declare("get_metrics", "Lay trang thai, CPU, memory, ty le loi va lan deploy gan nhat.",
             ["service"], service=_SERVICE),
    _declare("search_logs", "Tim log cua mot service. Bo trong keyword de lay cac dong moi nhat.",
             ["service"], service=_SERVICE, keyword=_TEXT),
    _declare("read_runbook", "Doc quy trinh xu ly su co cua doi van hanh."),
    _declare("propose_action",
             "Ket thuc dieu tra va de xuat mot hanh dong: restart_service, rollback, scale_out, no_action, escalate.",
             ["service", "action", "root_cause", "evidence"],
             service=_SERVICE, action=_TEXT, root_cause=_TEXT, evidence=_TEXT),
]
FUNCTIONS = {"get_metrics": get_metrics, "search_logs": search_logs, "read_runbook": read_runbook}
