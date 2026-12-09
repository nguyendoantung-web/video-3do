---
name: video-3do
description: Cửa vào chung của bộ dựng video 3Độ Agency. Hỏi brief một lần, chọn đúng dòng video (kiến thức đồ hoạ cho page Tư Duy Quảng Cáo, Bố dặn con gái cho Góc Khuất Kinh Doanh, Founder quay thật) rồi chuyển sang skill của dòng đó. Dùng khi người dùng gõ /video-3do:video-3do, hoặc nói "làm video 3Độ", "dựng video cho page", "làm reel", "video Góc Khuất", mà chưa rõ dòng nào.
argument-hint: <chủ đề hoặc đường dẫn video> [cứ làm luôn]
---

# Bộ dựng video 3Độ

Luôn nói tiếng Việt, ngắn gọn, gọi người dùng là anh/chị theo cách họ xưng. Mọi lệnh chạy bằng Python của máy:

```
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/<script>.py" ...
```

Đặt `PYTHONIOENCODING=utf-8` trước lệnh nếu chạy trong PowerShell.

## Bước 0. Môi trường

Chạy `python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/common.py"` không lỗi và `ffmpeg -version` (hoặc ffmpeg bản winget) chạy được là đủ. Chưa được thì làm skill **cai-dat** trước.

Đọc `${CLAUDE_PLUGIN_ROOT}/docs/chuan-thuong-hieu.md` một lần trong phiên. Mọi chữ viết lên màn hình theo trang đó.

## Bước 1. Brief, hỏi gộp một lần

Chỉ hỏi những gì người dùng chưa nói:

- **Dòng video**: kiến thức đồ hoạ / Bố dặn con gái / Founder quay thật
- **Chủ đề hoặc đầu vào**: chủ đề, bài viết có sẵn, hoặc đường dẫn video thô
- **Dịch vụ dẫn tới** (nếu là video bán hàng): Facebook Ads, quản trị page, tư vấn doanh nghiệp, bảo vệ tài sản số
- **Chế độ**: duyệt từng bước (mặc định) hay "cứ làm luôn"

Đoán được thì đừng hỏi. Có đường dẫn video quay thật thì là Founder. Nói "bố con", "Góc Khuất" thì là Bố dặn con gái. Đưa chủ đề kiến thức quảng cáo thì là video kiến thức.

## Bước 2. Chuyển skill

| Dòng | Skill |
|---|---|
| Kiến thức đồ hoạ | **kien-thuc** |
| Bố dặn con gái | **bo-dan-con** |
| Founder quay thật | **founder-noi** |

Xong video thì làm skill **ban-giao** (soát, caption, cất file).

## Điểm dừng chung

Chế độ duyệt từng bước dừng ở: kịch bản (hoặc bảng cắt), ảnh xem trước, bản dựng. Chế độ "cứ làm luôn" chỉ dừng trước khi bàn giao bản cuối.

Không bao giờ tự đăng bài, tự chạy quảng cáo, tự gửi tin nhắn. Những việc đó người duyệt làm.

## Khi bị chặn

Thử hết các đường khác trước rồi mới nhờ người dùng làm tay. Lỗi gặp lần hai thì ghi vào `${CLAUDE_PLUGIN_ROOT}/docs/nhat-ky-loi.md` và đề xuất sửa skill.
