# Lab: AI Agent trực sự cố Cloud (60 phút)

Bạn hoàn thiện một agent nhận sự cố qua GitHub Issue, tự điều tra và đề xuất cách xử lý.
Hạ tầng trong `data/` là mô phỏng.

## Chuẩn bị
1. Bấm **Use this template**, tạo repo **Public**.
2. Tạo API key miễn phí tại https://aistudio.google.com/apikey (không bật billing).
3. Vào Settings > Secrets and variables > Actions, thêm secret `GEMINI_API_KEY`.
   Không dán key vào file hay Issue.

## Ba việc cần làm
| TODO | File | Kết quả cần đạt |
|---|---|---|
| 1 | `tools.py` | `search_logs` lọc log theo service và từ khóa |
| 2 | `prompt.md` | Quy trình và quy tắc an toàn cho agent |
| 3 | `policy.json` | `restart_service` tự chạy; `rollback`, `scale_out` cần duyệt |

Mỗi lần commit, tab Actions chạy "Tu cham TODO". Trước khi làm xong, dấu đỏ là bình thường.

## Bốn sự cố để thử
Mở lần lượt từng Issue, đợi agent trả lời rồi mới mở Issue sau.
1. `checkout-api phản hồi rất chậm`
2. `payment-api báo lỗi 500 khi thanh toán`
3. `Kiểm tra giúp search-api`
4. `report-api bị timeout`

Khi agent chờ duyệt, gắn nhãn `approved` vào Issue để thực thi.
