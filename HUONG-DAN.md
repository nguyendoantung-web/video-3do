# Hướng dẫn dùng bộ video 3Độ

Dành cho đội Marketing 3Độ: MM, Content Marketing, Content Creator, thực tập sinh. Không cần biết code, chỉ cần nói chuyện với Claude bằng tiếng Việt.

## 1. Cài đặt (một lần, khoảng 15 phút)

Cần: app Claude bản desktop có tab Code, máy Windows 10/11 hoặc Mac, ổ trống ít nhất 5GB, tài khoản GitHub đã được mời vào repo này.

1. Cài Python bản mới ở python.org. Windows nhớ tích "Add python.exe to PATH". Khởi động lại Claude.
2. Trong Claude, tab **Code**, mở mục **Plugins**, thêm marketplace `nguyendoantung-web/video-3do`, cài plugin **video-3do**.
3. Mở một thư mục làm việc bất kỳ và nói: **"cài đặt video 3Độ"**. Claude tự cài ffmpeg, thư viện Python, rồi hỏi anh chị muốn xuất video ra thư mục nào.

Lần đầu chép lời video, máy tải thêm model nghe tiếng Việt khoảng 500MB.

## 2. Làm video

Nói một câu là đủ, Claude tự hỏi phần còn thiếu:

| Muốn làm | Nói với Claude |
|---|---|
| Video kiến thức cho page | "Làm video kiến thức 3Độ về chủ đề tần suất quảng cáo bao nhiêu là khách chán" |
| Video Bố dặn con gái | "Làm tập bố con về chủ đề tuyển người đầu tiên" |
| Dựng video quay thật | "Dựng video này giúp anh" rồi kéo file video vào |
| Chưa biết chọn dòng nào | Gõ `/video-3do:video-3do` |

Claude dừng cho anh chị duyệt ở các mốc: kịch bản hoặc bảng cắt, ảnh xem trước hoặc storyboard, bản dựng. Bận thì nói **"cứ làm luôn"**, Claude chỉ dừng trước khi bàn giao. Riêng storyboard video Bố dặn con gái luôn phải duyệt, vì tạo clip AI tốn lượt.

## 3. Duyệt và bàn giao

1. Claude gọi người soát riêng xem lại video: lỗi chính tả, nghe sai, chữ che mặt, sai màu, sai màn kết.
2. Anh chị xem bản cuối. Chưa ưng thì nói cụ thể: "câu thứ 3 đọc sai chữ BM", "phụ đề che cằm".
3. Ưng rồi thì nói **"video đạt"**. Claude chuyển video vào `Hoan_thanh`, cho file thành phần vào Thùng rác, viết sẵn caption và bình luận ghim.

Claude không tự đăng bài, không tự chạy quảng cáo. Đăng và tiêu tiền là việc của người duyệt.

## 4. Mỗi dòng video ra sao

**Kiến thức đồ hoạ.** Nền trắng kẻ lưới, thẻ xanh nổi khối, giọng nam đọc nhanh, 35 đến 50 giây, kết bằng lời mời nhắn tin cho Ba Độ tư vấn. Một người làm được 3 đến 5 video một ngày. Ngân hàng 30 chủ đề nằm trong [docs/quy-trinh-video-kien-thuc.md](docs/quy-trinh-video-kien-thuc.md).

**Bố dặn con gái.** Con gái hỏi một chuyện quản trị, bố trả lời, cuối video bố quay sang hỏi thẳng Sếp. Clip tạo bằng Veo 3 trên Google Flow từ ảnh mẫu nhân vật. Claude soạn prompt từng cảnh, tải clip, nhận cảnh bằng cách nghe lời thoại, rồi ráp thành video có phụ đề vàng.

**Founder quay thật.** Quay điện thoại, nhìn máy, nói thoải mái. Claude chép lời, lập bảng cắt khoảng lặng, từ "ờ, ừm" và câu nói lặp cho anh chị duyệt, rồi dựng phụ đề gọn, logo nhỏ và màn kết "Bạn chưa rõ thì nhắn nhé ?".

## 5. Gặp lỗi

Nói với Claude lỗi gặp phải. Lỗi gặp lần hai được ghi vào [docs/nhat-ky-loi.md](docs/nhat-ky-loi.md) để sửa tận gốc ở skill.

## 6. Cập nhật plugin

Người phụ trách sửa skill hoặc script, tăng số `version` trong `.claude-plugin/plugin.json` và `marketplace.json`, đẩy lên GitHub. Mọi người vào Plugins bấm cập nhật.
