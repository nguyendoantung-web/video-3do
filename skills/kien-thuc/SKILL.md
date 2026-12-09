---
name: kien-thuc
description: Sản xuất video kiến thức dạng đồ hoạ giải thích cho page Tư Duy Quảng Cáo, 3 Độ Agency (nền trắng kẻ lưới, thẻ xanh nổi khối, tiêu đề 2 dòng, phụ đề chạy theo giọng đọc, màn kết mời nhắn tin Ba Độ tư vấn, chỉ 3 màu logo 3Độ). Không cần quay, không cần người lên hình. Dùng khi người dùng nói "làm video kiến thức 3Độ", "video giải thích cho page", "video đồ hoạ tư duy quảng cáo", "làm reel kiến thức về chủ đề X".
argument-hint: <chủ đề> [cứ làm luôn]
---

# Video kiến thức đồ hoạ

Đầu vào: một chủ đề. Đầu ra: MP4 1080×1920, 35 đến 50 giây, giọng nam tiếng Việt, đăng Reels page dc3doagency, TikTok, YouTube Shorts.

Trước khi viết, đọc:
- `${CLAUDE_PLUGIN_ROOT}/docs/quy-trinh-video-kien-thuc.md`: công thức kịch bản, kiểu hình, ngân hàng 30 chủ đề, cách đo sau khi đăng.
- `${CLAUDE_PLUGIN_ROOT}/docs/chuan-thuong-hieu.md`: màu, chữ, giọng văn, từ cấm.
- Lấy thư mục kịch bản: `python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/common.py"`, khoá `thu_muc_kich_ban`. Kịch bản nằm trong `<thu_muc_kich_ban>/kien_thuc/`.

## Các bước

1. **Chốt chủ đề.** Xác định trụ nội dung (Facebook Ads 40%, video ngắn 30%, quản trị 20%, bảo vệ tài sản số 10%) và một dịch vụ dẫn tới. Người dùng chỉ đưa chủ đề thì tự chọn, không hỏi lại.
2. **Viết kịch bản** `kbNN_<ten-khong-dau>.json`. Mẫu chuẩn: `${CLAUDE_PLUGIN_ROOT}/templates/kien-thuc/kb01_view-nhieu-khong-ra-khach.json`. Công thức 9 đến 13 câu:
   nghịch lý → lật lại → gọi tên khung N bước → mỗi bước 1 hoặc 2 câu → câu đảo cách hỏi → câu mời nhắn tin cho Ba Độ tư vấn, gắn với nhu cầu của chủ đề.
   - Mỗi câu `say` tối đa 16 chữ, gọi người xem là Sếp, viết số bằng chữ khi dễ đọc sai.
   - `head` 2 dòng. Câu nào bỏ `head` thì giữ tiêu đề câu trước.
   - Điền `ngay` (YYYY-MM-DD) và `ten_file` (nội dung ngắn). Script tự đặt tên `<ngay>_<Noi-dung>.mp4` trong thư mục xuất.
3. **Kiểu hình** (`vis.type`): `compare`, `list` (có hoặc không `active`), `stat`, `split`, `gauge`, `chip`, `cta`. Phụ trợ: `tag`, `warn`, `ring` với thời điểm `tag_at`, `warn_at`, `ring_at` (0 đến 1). Bảng trường đầy đủ ở mục 4 của tài liệu quy trình. `value` nên tối đa 14 ký tự.
4. **Gửi kịch bản duyệt** dạng bảng: câu, tiêu đề, kiểu hình. "Cứ làm luôn" thì bỏ qua.
5. **Xem trước** (nhanh, chưa tạo giọng):
   ```
   python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/dung_kien_thuc.py" <kichban.json> --xem-truoc
   ```
   Mở ảnh `<tên video>_xem-truoc.jpg`, tự soát chữ tràn, chữ đè, lỗi dấu, rồi sửa kịch bản.
6. **Dựng**: chạy lại lệnh không có `--xem-truoc`. Lần đầu tạo giọng mất khoảng 5 phút cho 12 câu nên chạy nền. Giọng lưu theo nội dung câu, sửa một câu chỉ tạo lại câu đó.
7. Làm tiếp skill **ban-giao**.

## Tuỳ chọn trong kịch bản

`voice` (mặc định vi-VN-NamMinhNeural), `rate` (+23%, không chậm hơn), `pitch` (-2Hz), `music` + `music_vol` (mặc định 0.08), `logo_goc` (logo nhỏ trên cùng, mặc định bật), `tieng_pop` (tiếng nhấn khi hiện hình, mặc định bật).

## Thêm kiểu hình mới

Sửa `build_visual` trong `engine/dung_kien_thuc.py`. Vùng hình là layer 1080×1000 đặt ở y=470, tâm dọc `CY=520`. Dùng `card`, `pill`, `badge`, `draw_rich`, `side_card` có sẵn để giữ phong cách. Chỉ học cách dựng từ video mẫu, không chép lời, khung tư duy hay số liệu của kênh khác.
