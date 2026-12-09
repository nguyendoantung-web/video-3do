# Đốt phụ đề kiểu video mẫu "lồng chim": cụm 2-3 chữ, VIẾT HOA, chữ đang đọc tô vàng,
# font đậm hẹp hơi nghiêng, đặt ở 76% chiều cao khung hình.
# Cách chạy: python phu_de.py <video_vao.mp4> <tu.json> <video_ra.mp4>
# tu.json: [{"w": "Bố", "t": 0.26, "e": 0.45}, ...]  (giây, theo video vào)
import json, sys, subprocess, glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from common import *  # ffmpeg, ffprobe, font, logo, CC0, ANH_BO, ANH_CON, NHAC_NEN, THU_MUC_XUAT

src, words_path, out = sys.argv[1:4]
FF = ffmpeg(); FFP = ffprobe()
info = json.loads(subprocess.check_output([FFP, "-v", "error", "-select_streams", "v:0", "-show_entries",
                                           "stream=width,height,r_frame_rate:format=duration", "-of", "json", src]))
W, H = info["streams"][0]["width"], info["streams"][0]["height"]
num, den = map(int, info["streams"][0]["r_frame_rate"].split("/")); FPS = num / den
DUR = float(info["format"]["duration"])
YELLOW, WHITE = (255, 212, 0), (255, 255, 255)

font = ImageFont.truetype(font("phu_de"), int(W * 0.078))
try: font.set_variation_by_name("Bold Condensed")
except Exception: pass

words = json.load(open(words_path, encoding="utf-8"))
# gom cụm: tối đa 3 chữ, ngắt khi có dấu câu hoặc khoảng nghỉ > 0.25s
chunks, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    gap = words[i + 1]["t"] - w["e"] if i + 1 < len(words) else 9
    if len(cur) == 3 or w["w"][-1] in ",.?!" or gap > 0.25 or w.get("br"):
        chunks.append(cur); cur = []
if cur: chunks.append(cur)

cache = {}
def render(ci, act):
    key = (ci, act)
    if key in cache: return cache[key]
    ch = chunks[ci]; toks = [w["w"].strip(",.?!").upper() for w in ch]
    sp = int(W * 0.018); widths = [font.getbbox(t)[2] - font.getbbox(t)[0] for t in toks]
    tw = sum(widths) + sp * (len(toks) - 1); th = int(font.size * 1.35)
    pad = 30; img = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(shadow); d = ImageDraw.Draw(img)
    x = pad
    for k, t in enumerate(toks):
        bx = x - font.getbbox(t)[0]
        ds.text((bx + 3, pad + 4), t, font=font, fill=(0, 0, 0, 200), stroke_width=4, stroke_fill=(0, 0, 0, 200))
        d.text((bx, pad), t, font=font, fill=YELLOW if k == act else WHITE, stroke_width=2, stroke_fill=(20, 20, 20, 255))
        x += widths[k] + sp
    shadow = shadow.filter(ImageFilter.GaussianBlur(3)); shadow.alpha_composite(img)
    # nghiêng nhẹ như chữ mẫu
    sh = 0.12; out_img = shadow.transform((shadow.width + int(shadow.height * sh), shadow.height), Image.AFFINE,
                                          (1, sh, -shadow.height * sh, 0, 1, 0), Image.BICUBIC)
    cache[key] = out_img; return out_img

dec = subprocess.Popen([FF, "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", f"{FPS}",
                        "-i", "-", "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                        "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
n = 0; fsz = W * H * 3
while True:
    buf = dec.stdout.read(fsz)
    if len(buf) < fsz: break
    t = n / FPS; fr = Image.frombytes("RGB", (W, H), buf).convert("RGBA")
    for ci, ch in enumerate(chunks):
        end = chunks[ci + 1][0]["t"] if ci + 1 < len(chunks) and chunks[ci + 1][0]["t"] - ch[-1]["e"] < 0.6 else ch[-1]["e"] + 0.25
        if ch[0]["t"] - 0.03 <= t < end:
            act = max([k for k, w in enumerate(ch) if t >= w["t"] - 0.03] or [0])
            im = render(ci, act); fr.alpha_composite(im, ((W - im.width) // 2, int(H * 0.76) - im.height // 2))
            break
    enc.stdin.write(fr.convert("RGB").tobytes()); n += 1
enc.stdin.close(); enc.wait(); print("XONG", out, f"{n} khung")
