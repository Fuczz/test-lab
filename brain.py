"""Hai bo nao cung giao dien next(results) -> danh sach (id, ten_cong_cu, tham_so)."""
import json
import os
import time

from tools import DECLARATIONS, NAMES

MODELS = [os.getenv("GEMINI_MODEL") or "gemini-3.8-flash", "gemini-3.5-flash-lite"]


CALL_SECONDS = 40       # moi lan goi Gemini cho toi da 40 giay
TOTAL_SECONDS = 150     # ca cuoc dieu tra toi da 150 giay, qua thi chuyen sang offline


class GeminiBrain:
    def __init__(self, system, issue):
        from google import genai
        from google.genai import types
        self.client = genai.Client(http_options=types.HttpOptions(
            retry_options=types.HttpRetryOptions(attempts=1)))      # tu quan ly viec thu lai
        self.system, self.issue = system, issue
        self.model, self.previous = None, None
        self.deadline = time.monotonic() + TOTAL_SECONDS

    def _create(self, model, content):
        left = self.deadline - time.monotonic()
        if left < 5:
            raise TimeoutError(f"qua {TOTAL_SECONDS} giay")
        extra = {"previous_interaction_id": self.previous} if self.previous else {}
        start = time.monotonic()
        status = "loi"
        try:
            out = self.client.interactions.create(
                model=model, input=content, tools=DECLARATIONS, system_instruction=self.system,
                timeout=min(CALL_SECONDS, left), **extra)
            status = "ok"
            return out
        except Exception as e:
            status = f"loi {type(e).__name__}: {str(e)[:200]}"
            raise
        finally:
            print(f"[{model}] {time.monotonic() - start:.1f}s {status}", flush=True)

    def next(self, results):
        content = self.issue if self.previous is None else [
            {"type": "function_result", "call_id": i, "name": n,
             "result": [{"type": "text", "text": json.dumps(r, ensure_ascii=False)}]} for i, n, r in results]
        # Luot dau thu lan luot tung model; cac luot sau giu model da chon va thu lai 1 lan
        error = None
        for model in [self.model] * 2 if self.model else MODELS:
            try:
                out = self._create(model, content)
                break
            except Exception as e:
                error = e
        else:
            raise error
        self.model, self.previous = model, out.id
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
