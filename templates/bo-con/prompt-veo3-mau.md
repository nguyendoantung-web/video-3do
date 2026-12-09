# Mẫu prompt Veo3 cho video Bố dặn con gái

Mỗi cảnh trong kịch bản là một khối prompt. Ghép ba phần: bối cảnh chung, góc máy và người nói, câu thoại. Phần ánh sáng và dòng "No subtitles..." giữ nguyên ở mọi cảnh để các clip ăn khớp màu.

## Bước 0. Ảnh mẫu Bố (làm một lần, cất vào `anh_mau`)

1. Mở Gemini hoặc Google Flow, tạo ảnh bằng Nano Banana.
2. Đính kèm ảnh thật khuôn mặt (tóc ngắn, 12/2026) và ảnh tham chiếu kiểu tóc.
3. Dán prompt:

```
Create a photorealistic vertical 9:16 portrait of the man in images 1 and 2. Keep his face exactly: same eyes, nose, mouth, jawline, face shape and skin tone, so people who know him recognize him immediately. Change only the hair: give him the fuller, neatly styled medium-length black hair swept to the side from image 3, with the hairline set a little higher so the forehead looks slightly high, natural and not bald. Gently retouch: brighter healthy skin, look about 3 to 5 years younger, keep it natural, no plastic skin. Outfit: navy pinstripe suit, crisp white shirt, white pocket square. Setting: quiet Vietnamese courtyard on a sunny late afternoon, tall green trees, old yellow walls and an iron gate softly blurred behind him. Lighting: soft natural daylight on the face with gentle fill, warm sun rim light on hair and shoulders, catchlights in the eyes. Waist-up, looking at the camera with a warm calm smile. No text.
```

Chưa giống mặt thì tạo lại, không dùng ảnh lệch mặt. Ảnh con gái dùng ảnh AI có sẵn `CONGAI.jpg`.

## Bối cảnh chung (đầu mọi prompt)

```
Vertical 9:16 cinematic dialogue scene in a quiet Vietnamese courtyard on a sunny late afternoon, tall green trees, old yellow walls and an iron gate in the background, warm natural sunlight.
```

Đổi bối cảnh cho cả tập thì sửa câu này và trường `setting` trong kịch bản, không đổi giữa chừng.

## Người nói

Bố:
```
The speaker is the father (the Vietnamese man in the BO reference image: about 40, slim face, high forehead, neatly styled medium-length black hair swept to the side, navy pinstripe suit, white shirt, white pocket square).
```

Con gái:
```
The speaker is the daughter (the Vietnamese woman in the CONGAI reference image: about 22, long straight black hair, dark green silk shirt).
```

## Câu thoại và ánh sáng (cuối mọi prompt)

```
Speaking in Vietnamese, fast natural pace starting in the first second, accurate lip sync, the speaker says: "<CÂU THOẠI TIẾNG VIỆT>" Lighting: soft natural daylight on the face with gentle fill, warm backlight rim from the sun, bright clear skin, catchlights in the eyes, cinematic commercial look, shallow depth of field. No subtitles, no captions, no on-screen text, no music.
```

## Góc máy hay dùng

| Góc trong kịch bản | Viết trong prompt |
|---|---|
| Cận | `Medium close-up, chest-up, turned slightly toward the camera.` |
| Trung cảnh | `Medium shot, waist-up, natural hand gestures.` |
| Qua vai | `Over-the-shoulder shot from behind the listener, focus on the speaker's face.` |
| Toàn cảnh mở đầu | `Wide shot, camera slides in as <hành động>; then she speaks.` |
| Bố nhìn thẳng máy (cảnh cuối) | `Medium close-up, the father turns to look straight into the camera and speaks directly to the viewer.` |

## Cảnh chèn (không ai nói trên hình)

```
Vertical 9:16 cinematic B-roll, <đồ vật hoặc cảnh>, warm natural light, slow push-in, shallow depth of field. No people speaking on camera. A warm Vietnamese male voice-over (the father, about 40) says quickly from the first second: "<CÂU THOẠI>" No subtitles, no captions, no on-screen text, no music.
```

## Trên Google Flow

1. Veo 3 (Fast hoặc Quality), Ingredients to Video, khung dọc 9:16.
2. Cảnh bố nói đính kèm ảnh Bố. Cảnh con nói đính kèm ảnh con gái. Cảnh có hai người đính kèm cả hai.
3. Dán nguyên prompt, giữ câu thoại tiếng Việt trong ngoặc kép.
4. Clip nào nói chậm, sai lời hoặc lệch mặt thì tạo lại cảnh đó. Không cần tự cắt, script ráp tự cắt khoảng lặng.
