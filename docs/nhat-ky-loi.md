# Nhật ký lỗi và cải tiến

Mỗi lỗi lặp lại ghi một dòng. Sửa xong ở skill hoặc script thì ghi chỗ đã sửa, để người sau không gặp lại.

| Ngày | Lỗi gặp | Nguyên nhân | Đã sửa ở đâu |
|---|---|---|---|
| 08/12/2026 | FFmpeg treo khi đọc ảnh tên `CON.jpg` | `CON` là tên dành riêng của Windows | Ảnh con gái đặt tên `CONGAI.jpg` |
| 08/12/2026 | Claude in Chrome không tải được clip Google Flow | Chrome chặn lượt tải do tiện ích bấm | Skill `bo-dan-con`: tải bằng trình duyệt riêng trong app Claude |
| 08/12/2026 | Thứ tự clip tải về không theo thứ tự cảnh | Flow xếp theo lúc tạo xong | Skill `bo-dan-con`: nghe lời thoại bằng faster-whisper để đặt tên `canhXX.mp4` |
| 08/12/2026 | edge-tts báo ConnectionClosedBeforeAudio | Máy chủ giọng đọc chặn tạm | Script tự thử lại 5 lần, giọng lưu theo câu |
| 08/12/2026 | Đọc âm thanh bằng thư viện `av` lỗi metadata | Bản `av` trên máy lỗi | Mọi script giải mã bằng ffmpeg ra numpy rồi mới đưa faster-whisper |
| 04/12/2026 | Tiêu đề viết hoa mỗi chữ, bị chê "kiểu AI" | Thói quen Title Case | Quy tắc chữ trong `chuan-thuong-hieu.md` |
