# video-3do

Bộ dựng video dọc 9:16 của 3Độ Agency, chạy trong Claude Code. Một người làm marketing, không cần biết dựng, ra được video đúng chuẩn thương hiệu 3Độ trong 15 đến 30 phút.

Quy trình trước, công cụ sau. Bộ này gói lại cách 3Độ đã làm thật cho ba dòng video từ tháng 12/2026, kèm lỗi đã gặp và cách sửa.

| Dòng video | Kênh | Làm từ | Thời gian một video |
|---|---|---|---|
| Kiến thức đồ hoạ | Page Tư Duy Quảng Cáo, 3 Độ Agency | Một chủ đề | 15 phút, không cần quay |
| Bố dặn con gái | Góc Khuất Kinh Doanh | Một bài học quản trị | 1 đến 2 giờ, clip AI trên Google Flow |
| Founder quay thật | Page anh Tùng, page 3Độ | Video quay điện thoại | 10 phút |

## Đọc gì trước

- Người dùng: [HUONG-DAN.md](HUONG-DAN.md)
- Chuẩn chữ, màu, giọng văn, màn kết: [docs/chuan-thuong-hieu.md](docs/chuan-thuong-hieu.md)
- Quy trình đầy đủ video kiến thức (công thức kịch bản, 30 chủ đề, cách đo): [docs/quy-trinh-video-kien-thuc.md](docs/quy-trinh-video-kien-thuc.md)
- Lỗi đã gặp: [docs/nhat-ky-loi.md](docs/nhat-ky-loi.md)

## Trong repo có gì

```
.claude-plugin/     khai báo plugin và marketplace
skills/
  video-3do/        cửa vào chung: hỏi brief, chọn dòng video
  cai-dat/          cài ffmpeg, thư viện Python, tạo ~/.video-3do.json
  kien-thuc/        video kiến thức đồ hoạ
  bo-dan-con/       video AI Bố dặn con gái
  founder-noi/      video Founder quay thật
  ban-giao/         soát, caption, cất file
agents/
  qa-video-3do.md   người soát độc lập, chỉ đọc và báo lỗi
engine/             script Python dựng video (ffmpeg, edge-tts, faster-whisper, pillow)
templates/          kịch bản mẫu, mẫu prompt Veo3, mẫu cấu hình máy
assets/             logo 3Độ
docs/               chuẩn thương hiệu, quy trình, nhật ký lỗi
```

## Nguồn cảm hứng

Cách tổ chức plugin (skill theo từng bước, điểm dừng duyệt, agent soát riêng) học từ plugin video-edit của Run By Linh. Toàn bộ quy trình, script và chuẩn thương hiệu trong repo này là của 3Độ, không chép mã hay nội dung của repo đó.

Repo công khai để mọi người xem và học cách 3Độ dựng quy trình video bằng Claude Code. Logo và nhận diện 3Độ thuộc về 3Độ Agency, dùng cho thương hiệu của mình thì thay bằng logo và chuẩn của mình.
