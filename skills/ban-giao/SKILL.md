---
name: ban-giao
description: Bước cuối của mọi video 3Độ. Gọi agent qa-video-3do soát bản dựng, sửa lỗi chặn, viết caption và bình luận ghim theo giọng 3Độ, rồi khi người duyệt nói đạt thì chuyển video vào Hoan_thanh và cho file thành phần vào Thùng rác. Dùng sau skill kien-thuc, bo-dan-con, founder-noi, hoặc khi người dùng nói "soát video", "viết caption cho video này", "video đạt rồi, dọn đi".
argument-hint: <đường dẫn video.mp4>
---

# Bàn giao video

## 1. Soát

Gọi subagent **qa-video-3do** (Agent tool) với đường dẫn video, dòng video và file kịch bản nếu có. Agent chỉ đọc và báo cáo.

- Báo **CẦN SỬA** có lỗi ❌: sửa kịch bản hoặc tham số, dựng lại, soát lại. Tối đa 2 vòng, sau đó đưa người dùng quyết.
- Báo **ĐẠT**: gửi video cho người dùng kèm 1 dòng tóm tắt soát.

## 2. Caption và bình luận ghim

Viết theo giọng 3Độ, không gạch ngang ngắt ý, không emoji dày đặc, viết hoa đầu câu:

- Mở bằng một khoảnh khắc nhận ra, 3 đến 5 câu kể liền, gọi người đọc là Sếp, kết bằng một câu hỏi mở.
- Hashtag: video kiến thức `#3DOAgency #TuDuyQuangCao` + 1 đến 2 hashtag chủ đề. Video Bố dặn con gái `#GocKhuatKinhDoanh #3DOAgency`. Video Founder `#DoanTung #3DOAgency`.
- Bình luận ghim: một câu mời hỏi thêm qua m.me/dc3doagency, gắn với dịch vụ của chủ đề.

Lưu caption vào file `.md` cạnh video. Không tự đăng, không tự chạy quảng cáo.

## 3. Cất file (chỉ khi người duyệt nói video đạt)

Lấy thư mục từ `python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/common.py"`.

1. Chuyển video `.mp4` và kịch bản hoặc storyboard `.md` vào `<thu_muc_xuat>/Hoan_thanh/`.
2. Trước khi dọn, chuyển ảnh mẫu, kịch bản, prompt chưa có bản sao ra `_anh_mau_nhan_vat`, `_luu_tru_kich_ban`.
3. Cho vào Thùng rác (không xoá hẳn): thư mục `_tam_...` của video, clip gốc `canhXX.mp4`, ảnh soát `_kiem-tra.jpg`, bản xem trước, storyboard ảnh.
   - Windows: dùng `Microsoft.VisualBasic.FileIO.FileSystem` với tuỳ chọn `SendToRecycleBin` trong PowerShell.
4. Báo lại dung lượng đã dọn.

Giữ nguyên: `_thu_vien_CC0`, `_anh_mau_nhan_vat`, kịch bản `.json`. Không dọn khi người dùng còn đang sửa.

## 4. Ghi lại lỗi

Lỗi nào gặp lần thứ hai thì thêm một dòng vào `${CLAUDE_PLUGIN_ROOT}/docs/nhat-ky-loi.md` và đề xuất sửa skill hoặc script.
