# Runbook van hanh
- Tran bo nho (OutOfMemoryError, memory > 90%): restart_service.
- Loi 5xx tang ngay sau khi deploy phien ban moi: rollback.
- CPU > 90% keo dai va hang doi day: scale_out.
- Metrics va log binh thuong: no_action.
- Khong du bang chung hoac khong khop muc nao: escalate.
