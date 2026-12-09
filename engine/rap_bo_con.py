# Ráp clip Veo3 (Google Flow) thành video Bố dặn con gái theo nhịp đã duyệt.
# - Mỗi cảnh: lấy canhXX.mp4 trong thư mục clip, chuẩn về dọc 1080x1920, cắt khoảng lặng đầu/cuối.
# - Đoạn dài hơn ~3,3 giây: tách góc máy mỗi ~3 giây bằng nhịp cắt cận / trung cảnh.
# - Thiếu clip cảnh nào: tự thay bằng ảnh tĩnh + giọng AI để video vẫn đủ.
# - Chuẩn âm lượng, nhạc nền nhỏ tự hạ khi có lời, màn kết logo, phụ đề kiểu video mẫu.
# Cách chạy: python rap_bo_con.py <kichban.json> <thu_muc_clip> <file_ra.mp4>
import json, os, sys, re, glob, subprocess, asyncio, tempfile, shutil
from PIL import Image, ImageOps, ImageDraw, ImageFont

import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from common import *  # ffmpeg, ffprobe, font, logo, CC0, ANH_BO, ANH_CON, NHAC_NEN, THU_MUC_XUAT

W, H, FPS, SR = 1080, 1920, 30, 48000
SHOT = 3.0
HERE = os.path.dirname(os.path.abspath(__file__))
LIB = CC0
MUSIC = NHAC_NEN
FALLBACK_IMG = {"Bố": ANH_BO, "Con": ANH_CON, "sổ": os.path.join(LIB, "anh", "so-tay-checklist.jpg"),
                "phở": os.path.join(LIB, "anh", "to-pho.jpg"), "xưởng": os.path.join(LIB, "anh", "xuong-may.jpg"),
                "bắt tay": os.path.join(LIB, "anh", "06_258657f8.jpg")}
def anh_chen(shot):
    """Cảnh chèn thiếu clip: chọn ảnh CC0 theo từ khoá trong mô tả góc máy."""
    s = shot.lower()
    return next((v for k, v in FALLBACK_IMG.items() if isinstance(k, str) and k.islower() and k in s), None)
VOICE = {"Bố": ("vi-VN-NamMinhNeural", "+45%", "-6Hz"), "Con": ("vi-VN-HoaiMyNeural", "+38%", "+0Hz")}
FF = ffmpeg(); FFP = ffprobe()

cfg_path, clip_dir, out = sys.argv[1:4]
cfg = json.load(open(cfg_path, encoding="utf-8"))
work = tempfile.mkdtemp(prefix="rap_")
def run(args): subprocess.run([FF, "-v", "error", "-y"] + args, check=True)
def probe(p):
    j = json.loads(subprocess.check_output([FFP, "-v", "error", "-show_entries", "stream=codec_type,width,height:format=duration", "-of", "json", p]))
    v = [s for s in j["streams"] if s["codec_type"] == "video"][0]
    return float(j["format"]["duration"]), v["width"], v["height"], any(s["codec_type"] == "audio" for s in j["streams"])
def voiced(p, a=0.0, b=None):
    """Các đoạn có tiếng nói (giây) dựa trên silencedetect."""
    args = [FF, "-hide_banner", "-i", p, "-af", "silencedetect=n=-33dB:d=0.18", "-f", "null", "-"]
    log = subprocess.run(args, capture_output=True, text=True, errors="ignore").stderr
    dur = probe(p)[0]; st = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", log)]; en = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", log)]
    segs, cur = [], 0.0
    for s0, e0 in zip(st, en + [dur]):
        if s0 > cur + 0.05: segs.append((cur, s0))
        cur = e0
    if cur < dur - 0.05: segs.append((cur, dur))
    return [s for s in segs if s[1] - s[0] > 0.08]

VF_NORM = f"scale='if(gt(a,{W}/{H}),-2,{W})':'if(gt(a,{W}/{H}),{H},-2)',crop={W}:{H},setsar=1,fps={FPS}"
# logo 3Độ nhỏ ở góc trên phải; không che dấu nhận biết AI của Flow ở góc dưới
LOGO_XY = (950, 150)   # tâm logo trên khung 1080x1920
AF_NORM = f"aresample={SR},aformat=channel_layouts=stereo"

async def tts(text, who, mp3):
    import edge_tts
    v, r, p = VOICE[who]; words, audio = [], bytearray()
    async for ch in edge_tts.Communicate(text, v, rate=r, pitch=p, boundary="WordBoundary").stream():
        if ch["type"] == "audio": audio += ch["data"]
        elif ch["type"] == "WordBoundary": words.append((ch["offset"] / 1e7, (ch["offset"] + ch["duration"]) / 1e7))
    open(mp3, "wb").write(audio); return words

pieces, allwords, t = [], [], 0.0
for i, c in enumerate(cfg["clips"], 1):
    who = "Bố" if c["who"].startswith("Bố") else "Con"
    src = os.path.join(clip_dir, f"canh{i:02d}.mp4")
    norm = os.path.join(work, f"n{i:02d}.mp4")
    if os.path.exists(src):
        dur, w, h, has_a = probe(src)
        segs = voiced(src) if has_a else []
        segs = segs[c.get("bo_doan_dau", 0):]   # bỏ vài đoạn nói đầu clip khi kịch bản rút gọn
        a = max(0, segs[0][0] - 0.06) if segs else 0; b = min(dur, segs[-1][1] + 0.10) if segs else dur
        run(["-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src] + ([] if has_a else ["-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo"]) +
            ["-vf", VF_NORM + ",eq=brightness=0.02:contrast=1.04", "-af", AF_NORM, "-shortest", "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", norm])
        segs = [(max(0, s - a), min(b - a, e - a)) for s, e in segs if e > a and s < b]
        src_note = "clip Veo3"
    else:   # dự phòng: ảnh tĩnh + giọng AI
        mp3 = os.path.join(work, f"t{i:02d}.mp3"); wb = asyncio.run(tts(c["line"], who, mp3))
        a = max(0, wb[0][0] - 0.04); b = wb[-1][1] + 0.08
        img = (anh_chen(c.get("shot", "")) if "CẢNH CHÈN" in c.get("shot", "").upper() else None) or FALLBACK_IMG[who]
        if not os.path.exists(img): sys.exit(f"Thiếu ảnh dự phòng {img}. Kiểm tra anh_mau trong ~/.video-3do.json")
        L = b - a
        run(["-loop", "1", "-framerate", str(FPS), "-t", f"{L:.3f}", "-i", img, "-ss", f"{a:.3f}", "-t", f"{L:.3f}", "-i", mp3, "-vf",
             f"scale={int(W*1.08)}:{int(H*1.08)}:force_original_aspect_ratio=increase,crop={int(W*1.08)}:{int(H*1.08)},"
             f"crop={W}:{H}:'(iw-{W})/2':'(ih-{H})*(0.2+0.6*t/{L:.3f})',format=yuv420p",
             "-af", AF_NORM, "-t", f"{L:.3f}", "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", norm])
        segs = [(0, b - a)]; src_note = "ảnh tĩnh (chưa có clip)"
    d = probe(norm)[0]
    # phụ đề: rải chữ của kịch bản lên các đoạn có tiếng, theo độ dài chữ
    toks = c["line"].split(); tot_len = sum(len(x) for x in toks); voiced_len = sum(e - s for s, e in segs) or d
    k = 0; acc = 0.0
    for s, e in segs or [(0, d)]:
        share = round(len(toks) * (e - s) / voiced_len) if (s, e) != segs[-1] else len(toks) - k
        part = toks[k:k + max(1, share)] if k < len(toks) else []; k += len(part)
        if not part: continue
        L = sum(len(x) for x in part); tt = s
        for wd in part:
            dd = (e - s) * len(wd) / L; allwords.append({"w": wd, "t": round(t + tt, 3), "e": round(t + tt + dd * 0.92, 3)}); tt += dd
    if allwords: allwords[-1]["br"] = True
    # tách góc máy ~3 giây: luân phiên trung cảnh / cận (zoom 1.18)
    n = max(1, round(d / SHOT)); step = d / n
    for j in range(n):
        p = os.path.join(work, f"p{i:02d}_{j}.mp4"); z = 1.0 if j % 2 == 0 else 1.18
        vf = "null" if z == 1.0 else f"scale={W*z:.0f}:{H*z:.0f},crop={W}:{H}:(iw-{W})/2:(ih-{H})*0.30"
        run(["-ss", f"{j*step:.3f}", "-t", f"{step:.3f}", "-i", norm, "-vf", vf, "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", p])
        pieces.append(p)
    print(f"cảnh {i:02d} {who}: {d:.1f}s, {n} góc máy, nguồn {src_note}")
    t += d

# màn kết 3 giây
def end_card(path):
    cimg = Image.new("RGB", (W, H)); dr = ImageDraw.Draw(cimg)
    for y in range(H):
        q = y / H; dr.line([(0, y), (W, y)], fill=(int(21 + 10 * q), int(59 - 30 * q), int(151 - 60 * q)))
    word = Image.open(logo("logo-3do-chu.png")).convert("RGBA"); word = word.resize((760, int(760 * word.height / word.width)))
    dr.rounded_rectangle((120, 760, 960, 760 + word.height + 100), 40, fill="white"); cimg.paste(word, (160, 810), word)
    f1 = ImageFont.truetype(font("rat_dam"), 76); f2 = ImageFont.truetype(font("dam"), 50)
    def ct(y, s, f, col):
        bb = dr.textbbox((0, 0), s, font=f, stroke_width=5); dr.text(((W - bb[2] + bb[0]) // 2 - bb[0], y), s, font=f, fill=col, stroke_width=5, stroke_fill="black")
    ct(560, "GÓC KHUẤT KINH DOANH", f1, (255, 214, 0)); l1, l2 = cfg.get("end_lines", ["Sếp đang để việc gì", "nằm trong đầu một người?"]); ct(1120, l1, f2, "white"); ct(1190, l2, f2, "white"); ct(1290, "Bình luận để mình đọc nhé", f2, (0, 212, 189))
    cimg.save(path)
png = os.path.join(work, "ket.png"); end_card(png); endmp4 = os.path.join(work, "ket.mp4")
run(["-loop", "1", "-i", png, "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo", "-t", "3", "-vf", f"fps={FPS},fade=in:0:8", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p", endmp4])
pieces.append(endmp4); total = t + 3

lst = os.path.join(work, "ds.txt"); open(lst, "w", encoding="utf-8").write("".join(f"file '{p}'\n" for p in pieces))
joined = os.path.join(work, "noi.mp4")
run(["-f", "concat", "-safe", "0", "-i", lst, "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", joined])
mixed = os.path.join(work, "tron.mp4")
run(["-i", joined, "-stream_loop", "-1", "-i", MUSIC, "-filter_complex",
     f"[0:a]loudnorm=I=-14:TP=-1.5,asplit=2[v][sc];[1:a]volume=0.10,afade=t=out:st={total-2.5:.2f}:d=2.5[m];"
     f"[m][sc]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[md];[v][md]amix=inputs=2:duration=first:normalize=0[a]",
     "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{total:.2f}", mixed])
badge = os.path.join(work, "logo.png"); D = 128
bimg = Image.new("RGBA", (D, D), (0, 0, 0, 0)); bd = ImageDraw.Draw(bimg); bd.ellipse((0, 0, D - 1, D - 1), fill=(255, 255, 255, 235))
ic = Image.open(logo("logo-3do-tron.png")).convert("RGBA").resize((104, 104), Image.LANCZOS); bimg.paste(ic, (12, 10), ic); bimg.save(badge)
logoed = os.path.join(work, "logo.mp4")
run(["-i", mixed, "-i", badge, "-filter_complex", f"[0:v][1:v]overlay={LOGO_XY[0]-D//2}:{LOGO_XY[1]-D//2}:enable='lt(t,{total-3:.2f})'",
     "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", logoed]); mixed = logoed
wj = os.path.join(work, "tu.json"); json.dump(allwords, open(wj, "w", encoding="utf-8"), ensure_ascii=False)
subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(HERE, "phu_de.py"), mixed, wj, out], check=True)
shutil.rmtree(work, ignore_errors=True)
print(f"XONG {out}  {total:.1f}s, {len(pieces)-1} góc máy")
