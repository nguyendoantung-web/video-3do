---
name: founder-noi
description: Dựng video Founder quay thật (anh Tùng hoặc người của 3Độ nói trước điện thoại) theo phong cách chân thật của 3Độ. Chép lời, lập bảng cắt khoảng lặng, từ đệm, câu nói lặp để duyệt, rồi cắt, chuẩn khung dọc 1080×1920, chuẩn -14 LUFS, phụ đề gọn tô tối đa 2 từ khoá, logo nhỏ, màn kết "Bạn chưa rõ thì nhắn nhé ?". Dùng khi người dùng đưa video quay thật và nói "dựng video này", "cắt vấp", "làm phụ đề cho video anh Tùng", "edit talking-head".
argument-hint: <đường dẫn video thô> [cứ làm luôn]
---

# Video Founder quay thật

Đầu vào: video quay điện thoại, người nói nhìn máy. Đầu ra: MP4 1080×1920 đã cắt gọn, phụ đề, màn kết.

Phong cách chân thật: giữ nhịp thở tự nhiên, cắt thẳng, không zoom theo nhịp, không chuyển cảnh hiệu ứng, không emoji, không nhạc nền hoặc nhạc rất nhỏ. Đọc `${CLAUDE_PLUGIN_ROOT}/docs/chuan-thuong-hieu.md`.

## Bước 1. Brief

Hỏi gộp những gì còn thiếu: tên nội dung video (để đặt tên file), có kịch bản không (có thì so lời), 1 đến 3 từ khoá muốn tô, câu kết khác mặc định không.

Video người dùng đưa nằm trên Google Drive thì nhờ tải về máy rồi đưa đường dẫn. Không sửa file gốc.

## Bước 2. Bảng cắt

```
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/dung_founder.py" "<video>" --ten "<Tên nội dung>" --bang-cat
```

Script chép lời bằng faster-whisper (lưu cache, chạy lại không chép lại), bỏ từ đệm (ờ, ừm, ơ...), bỏ lần nói hỏng khi một cụm 2 đến 4 chữ bị nói lặp, cắt khoảng lặng dài hơn 0,35 giây. Ra `bang-cat.md` trong `<thu_muc_xuat>/_tam_founder_<Ten>/`.

Gửi bảng cắt cho người dùng duyệt: video gốc bao nhiêu giây, giữ bao nhiêu, bỏ những gì. Có kịch bản thì so lời giữ lại với kịch bản, báo câu bị mất.

Tuỳ chỉnh khi người dùng góp ý:
- Nghe dồn, mất chỗ thở: `--lang 0.6`
- Từ đệm là chủ ý (giọng kể chuyện): `--giu-tu-dem`
- Chép lời sai nhiều: `--mo-hinh medium` (chậm hơn, xoá `loi.json` trong thư mục tạm để chép lại)

## Bước 3. Dựng

```
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/dung_founder.py" "<video>" --ten "<Tên nội dung>" --tu-khoa "từ một,từ hai" [--ket "<câu kết>"]
```

Phụ đề trắng viền xanh đậm, tối đa 6 chữ mỗi trang, từ khoá tô ngọc 00D4BD, nằm ở 70% chiều cao khung để không che mặt. Logo 3Độ tròn góc trên phải. Màn kết 2,5 giây nền xanh đậm.

Video dài 10 đến 90 phút (livestream, buổi học): chép lời toàn bộ bằng `--bang-cat`, đọc `loi.json` để chọn các đoạn 30 đến 90 giây tự đứng được (có hook, trọn ý, không nhắc câu trước), cắt từng đoạn ra bằng `ffmpeg -ss <đầu> -to <cuối> -i <video> -c copy doan_NN.mp4`, rồi dựng từng đoạn như trên.

## Bước 4

Làm skill **ban-giao**. Video Founder cần soát kỹ hook: 3 giây đầu phải là câu nói có ý, không phải "Chào mọi người".
