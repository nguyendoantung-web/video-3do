---
name: cai-dat
description: Cài bộ dựng video 3Độ lần đầu trên máy Windows hoặc Mac (ffmpeg, Python, edge-tts, faster-whisper, pillow, numpy) và tạo file cấu hình ~/.video-3do.json chỉ chỗ xuất video, thư viện CC0, ảnh mẫu nhân vật. Dùng khi người dùng nói "cài đặt video 3Độ", "setup video", hoặc khi script báo thiếu ffmpeg, thiếu thư viện.
---

# Cài đặt bộ video 3Độ

Làm lần lượt, bước nào đã có thì bỏ qua. Báo người dùng một dòng sau mỗi bước.

## 1. Python

`python --version`. Cần 3.10 trở lên. Chưa có thì nhờ người dùng tải ở python.org (Windows: tích "Add python.exe to PATH"), rồi khởi động lại Claude.

## 2. ffmpeg

- Windows: `winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements`. Script tự tìm ffmpeg trong thư mục winget nên không cần sửa PATH.
- Mac: `brew install ffmpeg`.

Kiểm tra: `python -X utf8 -c "import sys; sys.path.insert(0, r'${CLAUDE_PLUGIN_ROOT}/engine'); from common import ffmpeg; print(ffmpeg())"`.

## 3. Thư viện Python

```
python -m pip install -r "${CLAUDE_PLUGIN_ROOT}/engine/requirements.txt"
```

Lần đầu chép lời, faster-whisper tải model "small" khoảng 500MB, chỉ một lần.

## 4. File cấu hình máy

Hỏi người dùng một lần, gộp các ý:
- Xuất video ra thư mục nào (mặc định `~/Video 3Do`, tức thư mục `Video 3Do` trong thư mục người dùng)
- Thư viện nhạc và ảnh CC0 ở đâu (thường là `<thư mục xuất>/_thu_vien_CC0`, trong đó có `nhac/` và `anh/`)
- Ảnh mẫu nhân vật Bố và con gái ở đâu (chỉ cần nếu làm dòng Bố dặn con gái)
- Kịch bản để ở đâu (mặc định `<thư mục xuất>/_kich_ban`)

Chép `${CLAUDE_PLUGIN_ROOT}/templates/video-3do.json` thành `~/.video-3do.json` (Windows: `%USERPROFILE%\.video-3do.json`) rồi sửa đường dẫn theo câu trả lời. Tạo các thư mục còn thiếu, kể cả `Hoan_thanh`.

## 5. Chạy thử

Dựng bản xem trước của kịch bản mẫu, không tốn giọng đọc:

```
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/dung_kien_thuc.py" "${CLAUDE_PLUGIN_ROOT}/templates/kien-thuc/kb01_view-nhieu-khong-ra-khach.json" --xem-truoc
```

Mở ảnh `_xem-truoc.jpg` vừa tạo trong thư mục xuất. Chữ hiện đủ dấu là cài xong.

## Lỗi hay gặp

- Font: script dùng Segoe UI có sẵn trên Windows. Trên Mac lùi về Arial. Muốn đổi font thì sửa `_FONT` trong `engine/common.py`.
- `ConnectionClosedBeforeAudio` khi tạo giọng: mạng chặn tạm, script tự thử lại. Lặp mãi thì đổi mạng.
- Không đặt file nào tên `CON.*`, `PRN.*`, `AUX.*` trên Windows.
