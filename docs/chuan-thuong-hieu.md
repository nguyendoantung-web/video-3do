# Chuẩn thương hiệu video 3Độ

Áp dụng cho mọi video làm bằng bộ video-3do. Người dựng (người hay Claude) đọc trang này một lần trước khi viết chữ nào lên màn hình.

Nguyên tắc 3Độ: quy trình trước, công cụ sau. AI tăng tốc quy trình tốt, không thay con người. Video tốn tiền thật (đăng công khai, chạy quảng cáo) luôn do người duyệt bấm.

## Ba dòng video

| Dòng | Kênh | Đầu vào | Skill |
|---|---|---|---|
| Video kiến thức đồ hoạ | Page Tư Duy Quảng Cáo, 3 Độ Agency (dc3doagency) | Một chủ đề | `kien-thuc` |
| Bố dặn con gái | Góc Khuất Kinh Doanh | Một bài học quản trị | `bo-dan-con` |
| Founder quay thật | Page cá nhân anh Tùng, page 3Độ | Video quay điện thoại | `founder-noi` |

## Màu

Chỉ dùng màu của logo 3Độ:

| Màu | Mã | Dùng cho |
|---|---|---|
| Xanh logo | `3370FF` | Nút, dòng 2 tiêu đề, điểm nhấn |
| Xanh đậm | `153B97` | Tiêu đề, nền màn kết |
| Ngọc | `00D4BD` | Từ khoá, cảnh báo, vạch nhấn |
| Xanh rất đậm | `0C2159` | Chữ đậm, viền chữ phụ đề |

Video kiến thức: nền trắng, không vàng, không đen, không đỏ. Riêng dòng Bố dặn con gái giữ phụ đề vàng VIẾT HOA theo video mẫu đã học, vì đó là nhận diện riêng của Góc Khuất.

## Chữ trên màn hình

1. Viết hoa đầu câu, không viết hoa chữ cái đầu mỗi từ. Đúng: "Giao việc rõ ba điều". Sai: "Giao Việc Rõ Ba Điều".
2. Chỉ viết hoa tên riêng (Doãn Tùng, 3Độ Agency, Góc Khuất) và viết tắt (AI, KPI).
3. Không emoji, không dấu gạch ngang dài để ngắt ý.
4. Phụ đề tô tối đa 2 từ khoá mỗi trang.
5. Tiêu đề 2 dòng: dòng 1 tối đa 20 ký tự, dòng 2 tối đa 24 ký tự.
6. Font có đủ dấu tiếng Việt. Thấy ô vuông hay dấu rời là lỗi chặn bàn giao.

## Giọng văn

- Gọi người xem là Sếp. Bình tĩnh, nói từ trải nghiệm, không hô hào.
- Câu ngắn, cụ thể. Mỗi câu lời đọc tối đa 16 chữ.
- Từ cấm: "Không thể bỏ lỡ", "Siêu hot", "Hãy cùng chúng tôi", "Bí mật", "Đột phá".
- Không bịa số liệu. Số nào xuất hiện phải có nguồn ghi trong file kịch bản. Không có số thì dùng chữ.
- Không khoe doanh thu, không hiển thị số tiền của khách, không thần thánh hoá AI.
- Viết số bằng chữ khi giọng máy dễ đọc sai ("ba giây" thay vì "3s").

## Âm thanh

- Giọng người: chuẩn hoá -14 LUFS. Video kiến thức: -13 LUFS cho to rõ trên điện thoại.
- Nhạc nền rất nhỏ (tối đa 0,08 đến 0,10) và tự hạ khi có lời, hoặc không nhạc.
- Chỉ dùng nhạc có bản quyền hoặc CC0 trong thư viện `_thu_vien_CC0`.

## Hình và nhịp

- Hook trong 3 giây đầu là câu nói thật hoặc tình huống cụ thể, không chào hỏi.
- Cắt thẳng. Không chuyển cảnh glitch, whip, light leak.
- Tối đa 4 đến 6 đồ hoạ mỗi video, không để 2 đồ hoạ hiện cùng lúc.
- Video Bố dặn con gái: đổi góc máy khoảng 3 giây một lần.
- Video có nhân vật AI: mặt Bố đúng ảnh mẫu trong thư mục `anh_mau` (cấu hình ở `~/.video-3do.json`).

## Màn kết

| Dòng | Câu kết |
|---|---|
| Video kiến thức | Mời nhắn tin cho Ba Độ tư vấn, gắn với nhu cầu của chủ đề. Không kết bằng "theo dõi page". |
| Bố dặn con gái | Câu hỏi ngược lại Sếp (2 dòng) và "Bình luận để mình đọc nhé". |
| Founder quay thật | "Bạn chưa rõ thì nhắn nhé ?" |

## Đặt tên và cất file

- Tên video: `<năm-tháng-ngày>_<Noi-dung-khong-dau>.mp4`, ví dụ `2026-12-08_Bo-dan-con-gai_Giao-viec-ro-ba-dieu.mp4`.
- Video ra nằm trong `thu_muc_xuat`. Người duyệt nói đạt thì chuyển video và kịch bản `.md` vào `Hoan_thanh`.
- Sau khi đạt, file thành phần (thư mục `_tam_...`, clip gốc, ảnh soát) cho vào Thùng rác, không xoá hẳn. Không dọn khi còn đang sửa.
- Ảnh mẫu nhân vật, thư viện CC0, kịch bản `.json` luôn giữ lại.

## Danh sách soát trước khi bàn giao

- [ ] Hook 3 giây đầu là câu nói thật hoặc tình huống cụ thể
- [ ] Giọng không đọc sai từ (viết tắt, số, tên riêng)
- [ ] Phụ đề khớp lời, không tràn quá 2 dòng, không lỗi dấu
- [ ] Mặt nhân vật khớp ảnh mẫu (video AI)
- [ ] Không chuyển cảnh hiệu ứng, tối đa 4 đến 6 đồ hoạ
- [ ] Không thông tin khách hàng, số tài khoản, ngân sách thật
- [ ] Độ to đúng chuẩn, nhạc không lấn lời
- [ ] Màn kết đúng câu của dòng video

## Nhật ký lỗi

Lỗi gặp lại lần hai thì ghi vào [nhat-ky-loi.md](nhat-ky-loi.md) và sửa ở skill, không sửa tay từng video.
