"""Hai bo nao cung giao dien next(results) -> danh sach (id, ten_cong_cu, tham_so)."""
import json
import os
import time

from tools import DECLARATIONS, NAMES

MODELS = [os.getenv("GEMINI_MODEL") or "gemini-3.8-flash", "gemini-3.5-flash-lite"]


class GeminiBrain:
    def __init__(self, system, issue):
        from google import genai
        self.client, self.system, self.issue = genai.Client(), system, issue
        self.model, self.previous = None, None

    def _create(self, model, content):
        extra = {"previous_interaction_id": self.previous} if self.previous else {}
        return self.client.interactions.create(
            model=model, input=content, tools=DECLARATIONS, system_instruction=self.system, **extra)

    def next(self, results):
        content = self.issue if self.previous is None else [
            {"type": "function_result", "call_id": i, "name": n,
             "result": [{"type": "text", "text": json.dumps(r, ensure_ascii=False)}]} for i, n, r in results]
        if self.model:                      # da chon model: giu nguyen, thu lai 1 lan khi loi tam thoi
            try:
                out = self._create(self.model, content)
            except Exception:
                time.sleep(15)
                out = self._create(self.model, content)
        else:                               # luot dau: thu lan luot tung model
            error = None
            for model in MODELS:
                try:
                    out, self.model = self._create(model, content), model
                    break
                except Exception as e:
                    error = e
            else:
                raise error
        self.previous = out.id
        return [(s.id, s.name, dict(s.arguments or {})) for s in out.steps if s.type == "function_call"]


class OfflineBrain:
    """Du phong khi khong co key hoac het quota: luat co dinh, KHONG phai AI."""
    model = "offline (luật cố định, không phải AI)"

    def __init__(self, system, issue):
        self.service = next((n for n in NAMES if n in issue), None)
        self.turn = 0

    def next(self, results):
        self.turn += 1
        s = self.service
        if s is None:
            return [("x", "propose_action", {"service": "khong ro", "action": "escalate",
                     "root_cause": "Issue không nêu tên service", "evidence": "Không có"})]
        if self.turn == 1:
            return [("a", "get_metrics", {"service": s}), ("b", "search_logs", {"service": s}),
                    ("c", "read_runbook", {})]
        m, logs = results[0][2], results[1][2] or []
        if m["status"] == "healthy":
            action, cause = "no_action", "Hệ thống bình thường"
        elif m["memory_percent"] > 90:
            action, cause = "restart_service", "Tràn bộ nhớ"
        elif m["cpu_percent"] > 90:
            action, cause = "scale_out", "Quá tải CPU"
        elif any("deployed" in x for x in logs):
            action, cause = "rollback", "Lỗi xuất hiện ngay sau khi deploy"
        else:
            action, cause = "escalate", "Không khớp runbook"
        return [("d", "propose_action", {"service": s, "action": action, "root_cause": cause,
                 "evidence": f"CPU {m['cpu_percent']}%, memory {m['memory_percent']}%, lỗi {m['error_rate_percent']}%"})]
