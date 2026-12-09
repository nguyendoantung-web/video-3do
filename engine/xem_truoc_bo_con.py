# Dựng BẢN XEM TRƯỚC video đối thoại bố con (ảnh tĩnh + giọng AI + phụ đề kiểu mẫu)
# để chốt nhịp trước khi tạo clip AI khớp miệng.
# Cách chạy: python xem_truoc_doi_thoai.py <kichban.json> <thu_muc_tam> <file_ra.mp4>
import asyncio, json, os, sys, subprocess, glob, wave, io
import edge_tts
from PIL import Image, ImageOps, ImageFilter, ImageEnhance, ImageDraw, ImageFont

import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from common import *  # ffmpeg, ffprobe, font, logo, CC0, ANH_BO, ANH_CON, NHAC_NEN, THU_MUC_XUAT

W, H, FPS = 1080, 1920, 30
SHOT_MAX = 3.2            # cứ khoảng 3 giây đổi góc máy
GAP = 0.06                # nghỉ giữa 2 lượt nói
VOICE = {"Bố": ("vi-VN-NamMinhNeural", "+45%", "-6Hz"), "Con": ("vi-VN-HoaiMyNeural", "+38%", "+0Hz")}
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = CC0
IMG = {
    "bo": (ANH_BO, 0.50, 0.24),
    "con": (ANH_CON, 0.50, 0.24),
    "so": (os.path.join(LIB, "anh", "so-tay-checklist.jpg"), 0.5, 0.5),
    "pho": (os.path.join(LIB, "anh", "to-pho.jpg"), 0.5, 0.5),
    "xuong": (os.path.join(LIB, "anh", "xuong-may.jpg"), 0.5, 0.5),
    "batay": (os.path.join(LIB, "anh", "06_258657f8.jpg"), 0.5, 0.5),
}
STORYBOARD_ONLY = "--storyboard" in sys.argv
sys.argv = [a for a in sys.argv if a != "--storyboard"]
MUSIC = NHAC_NEN
FF = ffmpeg()

cfg_path, work, out = sys.argv[1:4]
os.makedirs(work, exist_ok=True)
cfg = json.load(open(cfg_path, encoding="utf-8"))

# ---------- 1. giọng đọc ----------
async def tts(i, who, text):
    mp3, js = os.path.join(work, f"c{i:02d}.mp3"), os.path.join(work, f"c{i:02d}.json")
    if os.path.exists(js) and os.path.getsize(mp3) > 1000: return
    v, rate, pitch = VOICE[who]
    for k in range(5):
        try:
            audio, words = bytearray(), []
            async for ch in edge_tts.Communicate(text, v, rate=rate, pitch=pitch, boundary="WordBoundary").stream():
                if ch["type"] == "audio": audio += ch["data"]
                elif ch["type"] == "WordBoundary": words.append({"w": ch["text"], "t": ch["offset"] / 1e7, "e": (ch["offset"] + ch["duration"]) / 1e7})
            if audio and words:
                open(mp3, "wb").write(audio); json.dump(words, open(js, "w", encoding="utf-8"), ensure_ascii=False); return
        except Exception as e:
            print("  thử lại", i, type(e).__name__)
        await asyncio.sleep(3 * (k + 1))
    raise SystemExit(f"Không tạo được giọng cho câu {i}")

async def all_tts():
    for i, c in enumerate(cfg["clips"]):
        who = "Bố" if c["who"].startswith("Bố") else "Con"; c["_who"] = who
        await tts(i, who, c["line"]); print("giọng", i + 1, who)
asyncio.run(all_tts())

# ---------- 2. ghép âm thanh, cắt khoảng lặng đầu/cuối mỗi câu ----------
def pcm(mp3, a, b):
    return subprocess.check_output([FF, "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", "48000", "-"])
t, audio, allw, turns = 1.0, bytearray(b"\0\0" * 48000), [], []   # 1 giây mở đầu
for i, c in enumerate(cfg["clips"]):
    ws = json.load(open(os.path.join(work, f"c{i:02d}.json"), encoding="utf-8"))
    # gắn lại dấu câu từ kịch bản vào từng chữ, đánh dấu hết lượt nói
    toks = c["line"].split(); j = 0
    for w in ws:
        for k in range(j, min(j + 3, len(toks))):
            if toks[k].strip(",.?!").lower() == w["w"].lower():
                w["w"] = toks[k]; j = k + 1; break
    ws[-1]["br"] = True
    a, b = max(0, ws[0]["t"] - 0.04), ws[-1]["e"] + 0.08
    seg = pcm(os.path.join(work, f"c{i:02d}.mp3"), a, b)
    dur = len(seg) / 2 / 48000
    turns.append(dict(i=i, start=t, dur=dur, who=c["_who"], clip=c, words=[dict(w, t=w["t"] - a + t, e=w["e"] - a + t) for w in ws]))
    allw += turns[-1]["words"]; audio += seg; t += dur
    pad = int(GAP * 48000); audio += b"\0\0" * pad; t += GAP
END = 3.0; total = t + END
audio += b"\0\0" * int(END * 48000)
voice_wav = os.path.join(work, "giong.wav")
with wave.open(voice_wav, "wb") as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(48000); wv.writeframes(bytes(audio))
json.dump(allw, open(os.path.join(work, "tu.json"), "w", encoding="utf-8"), ensure_ascii=False)
print(f"Lời thoại {t:.1f}s, tổng {total:.1f}s, tốc độ {len(allw)/sum(x['dur'] for x in turns):.1f} chữ/giây")

# ---------- 3. chia góc máy ~3 giây ----------
def visual_for(turn, k):
    """k: số thứ tự góc máy trong lượt nói. Xen: cận người nói, trung cảnh, người kia lắng nghe."""
    shot = turn["clip"]["shot"].upper()
    if "CẢNH CHÈN" in shot:
        key = "so" if "SỔ" in shot else "pho" if "PHỞ" in shot or "NỒI" in shot else "batay" if "BẮT TAY" in shot else "xuong"
        return (key, [1.0, 1.25, 1.1][k % 3])
    me = "bo" if turn["who"] == "Bố" else "con"; other = "con" if me == "bo" else "bo"
    return [(me, 1.55), (me, 1.15), (other, 1.4)][k % 3]
shots = []
for tr in turns:
    ws = tr["words"]; s0 = tr["start"]; k = tr["i"] % 2   # lượt kế tiếp đổi cỡ cảnh, tránh đơn điệu
    while True:
        cand = [w for w in ws if w["e"] > s0 and w["e"] - s0 <= SHOT_MAX]
        end = tr["start"] + tr["dur"]
        if not cand or end - s0 <= SHOT_MAX + 0.8: shots.append((s0, end + GAP, visual_for(tr, k))); break
        # ưu tiên ngắt sau dấu câu
        punct = [w for w in cand if w["w"][-1:] in ",.?!" and w["e"] - s0 > 1.6]
        cut = (punct or cand)[-1]["e"] + 0.02
        shots.append((s0, cut, visual_for(tr, k))); s0 = cut; k += 1
print(len(shots), "góc máy, trung bình", round(sum(b - a for a, b, _ in shots) / len(shots), 2), "giây")

# ---------- 4. dựng hình ----------
cache = {}
def base(key):
    if key not in cache:
        p, fx, fy = IMG[key]
        im = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
        im = ImageOps.fit(im, (W, H), Image.LANCZOS, centering=(fx, min(0.5, fy + 0.1)))
        im = ImageEnhance.Brightness(im).enhance(1.04); im = ImageEnhance.Contrast(im).enhance(1.05)
        cache[key] = (im.resize((int(W * 1.6), int(H * 1.6)), Image.LANCZOS), fx, fy)
    return cache[key]
def frame(key, zoom, p):
    big, fx, fy = base(key); z = zoom * (1 + 0.035 * p)   # đẩy máy nhẹ
    cw, ch = W * 1.6 / z, H * 1.6 / z
    cx = fx * big.width; cy = (fy + (0.5 - fy) * (1 - 1 / z) * 0 ) * big.height if zoom > 1.2 else big.height / 2
    cy = cy if zoom > 1.2 else big.height / 2
    if zoom > 1.2: cy = fy * big.height + ch * 0.18
    x0 = min(max(0, cx - cw / 2), big.width - cw); y0 = min(max(0, cy - ch / 2), big.height - ch)
    return big.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))

def end_card():
    c = Image.new("RGB", (W, H), (21, 59, 151)); d = ImageDraw.Draw(c)
    for i in range(H):
        tt = i / H; d.line([(0, i), (W, i)], fill=(int(21 + 10 * tt), int(59 - 30 * tt), int(151 - 60 * tt)))
    word = Image.open(logo("logo-3do-chu.png")).convert("RGBA"); word = word.resize((760, int(760 * word.height / word.width)), Image.LANCZOS)
    d.rounded_rectangle((120, 760, 960, 760 + word.height + 100), 40, fill="white"); c.paste(word, (160, 810), word)
    f = ImageFont.truetype(font("rat_dam"), 76); f2 = ImageFont.truetype(font("dam"), 50)
    def ct(y, s, ff, col):
        b = d.textbbox((0, 0), s, font=ff, stroke_width=5); d.text(((W - b[2] + b[0]) // 2 - b[0], y), s, font=ff, fill=col, stroke_width=5, stroke_fill="black")
    ct(560, "GÓC KHUẤT KINH DOANH", f, (255, 214, 0)); el = cfg.get("end_lines", ["Sếp đang để việc gì", "nằm trong đầu một người?"]); ct(1120, el[0], f2, "white"); ct(1190, el[1], f2, "white")
    ct(1290, "Bình luận để mình đọc nhé", f2, (0, 212, 189))
    return c
END_IMG = end_card()

if STORYBOARD_ONLY:   # ảnh lưới storyboard + bảng cảnh, chưa render video
    cols, tw, th = 6, 240, 427; rows = (len(shots) + 1 + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 64)), "white"); dr = ImageDraw.Draw(sheet)
    fsb = ImageFont.truetype(font("dam"), 17); fs = ImageFont.truetype(font("thuong"), 15)
    md = [f"# Storyboard: {cfg['title']}", "", f"Tổng {total:.1f} giây, {len(shots)} góc máy, trung bình {sum(b-a for a,b,_ in shots)/len(shots):.1f} giây/góc.", "",
          "| # | Giây | Hình | Lời thoại đang nói |", "|---|---|---|---|"]
    names = {"bo": "Bố", "con": "Con gái", "so": "Cảnh chèn: sổ checklist", "pho": "Cảnh chèn: tô phở", "xuong": "Cảnh chèn: xưởng", "batay": "Cảnh chèn: bắt tay khách"}
    for k, (a, b, (key, z)) in enumerate(shots):
        im = frame(key, z, 0.5).resize((tw, th)); x, y = (k % cols) * tw, (k // cols) * (th + 64); sheet.paste(im, (x, y))
        said = " ".join(w["w"] for w in allw if a <= w["t"] < b)
        dr.text((x + 6, y + th + 2), f"{k+1}. {a:.1f}–{b:.1f}s", font=fsb, fill="black")
        dr.text((x + 6, y + th + 24), (said[:30] + "…") if len(said) > 30 else said, font=fs, fill=(60, 60, 60))
        kind = names[key] + (" (cận)" if z > 1.3 else " (trung)" if key in ("bo", "con") else "")
        md.append(f"| {k+1} | {a:.1f} → {b:.1f} | {kind} | {said} |")
    k = len(shots); x, y = (k % cols) * tw, (k // cols) * (th + 64); sheet.paste(END_IMG.resize((tw, th)), (x, y))
    dr.text((x + 6, y + th + 2), f"{k+1}. Màn kết {total-END:.1f}s", font=fsb, fill="black")
    md += [f"| {k+1} | {total-END:.1f} → {total:.1f} | Màn kết logo 3DO | {' '.join(cfg.get('end_lines', []))} |", "",
           "Âm thanh: giọng bố (nam) và con (nữ) nói khoảng 4,9 chữ/giây; nhạc piano CC0 rất nhỏ, tự hạ khi có lời; không tiếng hiệu ứng.",
           "Phụ đề: cụm 2 đến 3 chữ, VIẾT HOA, chữ đang đọc tô vàng, ở khoảng 76% chiều cao khung."]
    base_out = os.path.splitext(out)[0]
    sheet.save(base_out + "_storyboard.jpg", quality=88); open(base_out + "_storyboard.md", "w", encoding="utf-8").write("\n".join(md))
    print("STORYBOARD", base_out + "_storyboard.jpg"); sys.exit(0)

silent = os.path.join(work, "hinh.mp4")
enc = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", silent], stdin=subprocess.PIPE)
N = int(round(total * FPS)); si = 0
open_end = shots[0][0]
for n in range(N):
    tt = n / FPS
    if tt >= total - END:
        k = min(1, (tt - (total - END)) / 0.25); fr = Image.blend(Image.new("RGB", (W, H)), END_IMG, k)
    elif tt < open_end:   # 1 giây mở: toàn cảnh bố, máy trượt
        fr = frame("bo", 1.0, tt / open_end)
    else:
        while si + 1 < len(shots) and tt >= shots[si + 1][0]: si += 1
        a, b, (key, z) = shots[si]; fr = frame(key, z, (tt - a) / max(0.1, b - a))
    enc.stdin.write(fr.tobytes())
enc.stdin.close(); enc.wait()

# ---------- 5. trộn giọng + nhạc (nhạc nhỏ, tự hạ khi có lời) ----------
mixed = os.path.join(work, "hinh_tieng.mp4")
subprocess.run([FF, "-v", "error", "-y", "-i", silent, "-i", voice_wav, "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
    f"[1:a]loudnorm=I=-14:TP=-1.5,asplit=2[v][sc];[2:a]volume=0.10,afade=t=out:st={total-2.5:.2f}:d=2.5[m];"
    f"[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];[v][md]amix=inputs=2:duration=first:normalize=0[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", mixed], check=True)

# ---------- 6. phụ đề kiểu mẫu ----------
subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(HERE, "phu_de.py"), mixed, os.path.join(work, "tu.json"), out], check=True)
print("XONG", out, f"{total:.1f}s")
