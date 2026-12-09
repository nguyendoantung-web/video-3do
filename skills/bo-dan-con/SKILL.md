---
name: bo-dan-con
description: Làm video AI "Bố dặn con gái" cho Góc Khuất Kinh Doanh. Con gái hỏi một chuyện quản trị, bố trả lời bằng kinh nghiệm, cuối video bố quay sang hỏi thẳng Sếp. Viết kịch bản đối thoại, dựng storyboard và bản xem trước giọng AI, soạn prompt Veo3 cho Google Flow, tải và nhận clip, ráp thành MP4 có phụ đề vàng và màn kết Góc Khuất. Dùng khi người dùng nói "video bố con", "bố dặn con gái", "video Góc Khuất", "làm tập bố con về chủ đề X".
argument-hint: <bài học quản trị> [cứ làm luôn]
---

# Video Bố dặn con gái

Đầu vào: một bài học quản trị (giao việc, tuyển người, SOP, dòng tiền...). Đầu ra: MP4 1080×1920, 40 đến 50 giây, 14 đến 18 câu thoại, đổi góc máy khoảng 3 giây một lần.

Đọc trước: `${CLAUDE_PLUGIN_ROOT}/docs/chuan-thuong-hieu.md`. Lấy đường dẫn bằng `python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/common.py"`: kịch bản ở `<thu_muc_kich_ban>/bo_con/`, ảnh mẫu ở `anh_mau`, thư viện CC0 ở `thu_vien_cc0`.

Danh sách 30 tập đã lên ý tưởng nằm trên Notion, trang "Kịch bản video Bố–Con: Khởi nghiệp gọn, mỗi người làm ra nhiều hơn (30 tập)". Có Notion thì đọc để lấy tập kế tiếp.

## Bước 1. Kịch bản đối thoại

File `<ten-khong-dau>.json`, mẫu: `${CLAUDE_PLUGIN_ROOT}/templates/bo-con/giao-viec-ro-ba-dieu.json`.

| Trường | Ý nghĩa |
|---|---|
| `title` | Tên tập, dạng "Bố dặn con gái: ..." |
| `setting` | Bối cảnh chung |
| `end_lines` | 2 dòng câu hỏi ở màn kết |
| `clips[].who` | `Bố`, `Con`, hoặc `Bố (giọng đọc)` cho cảnh chèn |
| `clips[].shot` | Góc máy. Cảnh chèn ghi `CẢNH CHÈN: <đồ vật>` (sổ, phở, xưởng, bắt tay có sẵn ảnh dự phòng) |
| `clips[].line` | Câu thoại, tối đa khoảng 18 chữ |
| `clips[].kw` | 1 đến 2 từ khoá tô vàng trong phụ đề |
| `clips[].bo_doan_dau` | (tuỳ chọn) bỏ N đoạn nói đầu clip khi clip nói thừa |

Mạch chuẩn: con kể chuyện bực (hook) → bố hỏi lại → con lộ cái sai → bố gọi tên cái sai → con hỏi cách đúng → bố đưa khung 2 đến 3 ý → cảnh chèn minh hoạ → con băn khoăn → bố gỡ → một dữ kiện thật có nguồn (ví dụ Ritz-Carlton cho nhân viên tự chi tới 2.000 đô) → con hiểu ra → bố quay sang hỏi Sếp.

Con gọi "bố", xưng "con". Bố nói chậm rãi, ấm, không giảng đạo. Câu cuối bố nhìn thẳng máy hỏi Sếp. Gửi bảng kịch bản duyệt.

## Bước 2. Storyboard và bản xem trước

```
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/xem_truoc_bo_con.py" <kichban.json> <thu_muc_tam> <thu_muc_xuat>/<ngay>_Bo-dan-con-gai_<Noi-dung>.mp4 --storyboard
```

Ra `_storyboard.jpg` và `_storyboard.md` (bảng góc máy, giây, lời đang nói). **Luôn dừng chờ duyệt storyboard**, kể cả chế độ "cứ làm luôn". Duyệt xong chạy lại không có `--storyboard` để có bản xem trước ảnh tĩnh + giọng AI, chốt nhịp trước khi tốn lượt tạo clip.

## Bước 3. Prompt Veo3

Soạn `prompt_<ten>.md` theo `${CLAUDE_PLUGIN_ROOT}/templates/bo-con/prompt-veo3-mau.md`: một khối prompt tiếng Anh cho mỗi cảnh, giữ nguyên câu thoại tiếng Việt trong ngoặc kép, ghi rõ ảnh mẫu cần đính kèm (ảnh Bố, ảnh con gái, hoặc cả hai). Mặt Bố lấy theo ảnh mẫu trong `anh_mau`, không dùng ảnh studio cũ.

## Bước 4. Tạo và tải clip trên Google Flow

1. Veo 3, chế độ Ingredients to Video, khung dọc 9:16. Mỗi cảnh một clip 8 giây.
2. Tải clip bằng **trình duyệt riêng trong app Claude** (công cụ `mcp__Claude_Browser__*`, đã đăng nhập Flow): bấm "Tải xuống" trên từng ô clip. Claude in Chrome không tải được vì Chrome chặn lượt tải do tiện ích bấm. Không bắt người dùng tự tải từng clip.
3. File tải về nằm ở `%LOCALAPPDATA%\Claude-Data\<hồ sơ>\downloads-under-way\<số>\<guid>`, không có đuôi. Chép ra thư mục clip của tập.
4. Thứ tự hoàn thành trên Flow không theo thứ tự cảnh. Nghe từng clip bằng faster-whisper "small" (giải mã bằng ffmpeg ra numpy), so với câu thoại để đặt tên `canh01.mp4`, `canh02.mp4`...
5. Clip nói sai lời, nói chậm, lệch mặt thì tạo lại riêng cảnh đó.

## Bước 5. Ráp

```
python -X utf8 "${CLAUDE_PLUGIN_ROOT}/engine/rap_bo_con.py" <kichban.json> <thu_muc_clip> <thu_muc_xuat>/<ngay>_Bo-dan-con-gai_<Noi-dung>.mp4
```

Script tự cắt khoảng lặng đầu cuối clip, tách góc máy cận và trung khoảng 3 giây, chuẩn -14 LUFS, nhạc CC0 rất nhỏ tự hạ khi có lời, logo 3Độ nhỏ góc trên, màn kết Góc Khuất 3 giây, phụ đề cụm 2 đến 3 chữ VIẾT HOA, chữ đang đọc tô vàng. Cảnh nào thiếu clip thì tự thay bằng ảnh tĩnh + giọng AI để video vẫn đủ.

Không che hay xoá dấu nhận biết nội dung AI mà Flow gắn vào clip.

## Bước 6

Làm skill **ban-giao**. Kèm `_storyboard.md` làm kịch bản lưu cùng video khi chuyển vào `Hoan_thanh`.
