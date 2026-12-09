# Dựng video Founder quay thật (talking-head) theo chuẩn 3Độ: chép lời, cắt khoảng lặng, từ đệm và câu nói lặp,
# chuẩn khung 1080x1920, phụ đề gọn tô tối đa 2 từ khoá mỗi trang, logo nhỏ góc trên, màn kết "Bạn chưa rõ thì nhắn nhé ?".
#
# Cách chạy:
#   python dung_founder.py <video_tho.mp4> --ten "Noi dung video" --bang-cat      -> chỉ chép lời và lập bảng cắt để duyệt
#   python dung_founder.py <video_tho.mp4> --ten "Noi dung video" [--tu-khoa "khách,inbox"] [--ket "Bạn chưa rõ thì nhắn nhé ?"]
# Tuỳ chọn: --lang 0.35 (khoảng lặng dài hơn mức này thì cắt, giây), --mo-hinh small|medium, --giu-tu-dem
# File tạm và bảng cắt nằm trong <thu_muc_xuat>/_tam_founder_<ten>/ ; video ra <thu_muc_xuat>/<ngày>_<Ten-khong-dau>.mp4
import argparse, datetime, json, os, re, subprocess, sys, unicodedata
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg, ffprobe, font, logo, THU_MUC_XUAT

W, H, FPS, SR = 1080, 1920, 30, 48000
TU_DEM = {"ờ", "ừm", "ừ", "ơ", "ờm", "hừm", "ầy", "ừa"}
NAVY, BLUE, TEAL = (21, 59, 151), (51, 112, 255), (0, 212, 189)

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("--ten", required=True)
ap.add_argument("--bang-cat", action="store_true", help="chỉ lập bảng cắt, chưa dựng")
ap.add_argument("--tu-khoa", default="", help="từ khoá tô màu, ngăn bằng dấu phẩy")
ap.add_argument("--ket", default="Bạn chưa rõ thì nhắn nhé ?")
ap.add_argument("--lang", type=float, default=0.35); ap.add_argument("--mo-hinh", default="small")
ap.add_argument("--giu-tu-dem", action="store_true"); ap.add_argument("--ngay", default=datetime.date.today().isoformat())
A = ap.parse_args()
FF, FFP = ffmpeg(), ffprobe()


def khong_dau(s):
    s = s.replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    w = re.sub(r"[^A-Za-z0-9]+", " ", s).split()
    return "-".join(w).capitalize() if w else "Video"


slug = khong_dau(A.ten)
work = os.path.join(THU_MUC_XUAT, f"_tam_founder_{slug}"); os.makedirs(work, exist_ok=True)
out = os.path.join(THU_MUC_XUAT, f"{A.ngay}_{slug}.mp4")
dur = float(subprocess.check_output([FFP, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", A.video]).decode().strip())

# ---------- 1. chép lời (có cache) ----------
loi = os.path.join(work, "loi.json")
if not os.path.exists(loi):
    from faster_whisper import WhisperModel
    pcm = subprocess.run([FF, "-v", "error", "-i", A.video, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    print(f"Đang chép lời {dur:.0f} giây bằng faster-whisper {A.mo_hinh}...")
    segs, _ = WhisperModel(A.mo_hinh, device="cpu", compute_type="int8").transcribe(audio, language="vi", word_timestamps=True, vad_filter=True)
    words = [{"w": w.word.strip(), "t": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words if w.word.strip()]
    json.dump(words, open(loi, "w", encoding="utf-8"), ensure_ascii=False)
words = json.load(open(loi, encoding="utf-8"))
if not words: sys.exit("Không nghe được lời nói nào trong video.")

# ---------- 2. chọn chữ bỏ: từ đệm, cụm nói lặp ----------
bo = [False] * len(words); ly_do = {}
norm = lambda s: re.sub(r"[^\w]", "", s.lower())
if not A.giu_tu_dem:
    for i, w in enumerate(words):
        if norm(w["w"]) in TU_DEM: bo[i] = True; ly_do[i] = "từ đệm"
for n in (4, 3, 2):   # "con giao việc con giao việc cho bạn" -> bỏ lần nói hỏng đầu
    for i in range(len(words) - 2 * n + 1):
        a = [norm(words[i + k]["w"]) for k in range(n)]; b = [norm(words[i + n + k]["w"]) for k in range(n)]
        if a == b and not any(bo[i:i + n]):
            for k in range(n): bo[i + k] = True; ly_do[i + k] = "nói lặp"

# ---------- 3. đoạn giữ lại: nối các chữ giữ, cắt khoảng lặng dài ----------
keep = []
for i, w in enumerate(words):
    if bo[i]: continue
    s, e = max(0.0, w["t"] - 0.08), min(dur, w["e"] + 0.10)
    if keep and s - keep[-1][1] <= A.lang: keep[-1][1] = max(keep[-1][1], e)
    else: keep.append([s, e])
for k in range(len(keep) - 1):   # không để hai đoạn chồng nhau
    if keep[k][1] > keep[k + 1][0]: keep[k][1] = keep[k + 1][0] = (keep[k][1] + keep[k + 1][0]) / 2
giu = sum(e - s for s, e in keep)

# bảng cắt để duyệt
md = [f"# Bảng cắt: {A.ten}", "", f"Video gốc {dur:.1f} giây, giữ {giu:.1f} giây ({len(keep)} đoạn), bỏ {dur - giu:.1f} giây.", "",
      "| Từ giây | Đến giây | Bỏ gì | Lý do |", "|---|---|---|---|"]
prev = 0.0
for s, e in keep:
    if s - prev > 0.05:
        bi = [i for i, w in enumerate(words) if bo[i] and prev - 0.01 <= w["t"] < s + 0.01]
        txt = " ".join(words[i]["w"] for i in bi) or "(khoảng lặng)"
        why = ", ".join(sorted({ly_do[i] for i in bi})) or "khoảng lặng"
        md.append(f"| {prev:.2f} | {s:.2f} | {txt} | {why} |")
    prev = e
if dur - prev > 0.05: md.append(f"| {prev:.2f} | {dur:.2f} | (đuôi video) | khoảng lặng |")
md += ["", "## Lời giữ lại", "", " ".join(w["w"] for i, w in enumerate(words) if not bo[i])]
open(os.path.join(work, "bang-cat.md"), "w", encoding="utf-8").write("\n".join(md))
print("BẢNG CẮT", os.path.join(work, "bang-cat.md"))
if A.bang_cat: sys.exit(0)

# ---------- 4. cắt và chuẩn khung ----------
VF = f"scale='if(gt(a,{W}/{H}),-2,{W})':'if(gt(a,{W}/{H}),{H},-2)',crop={W}:{H},setsar=1,fps={FPS}"
fc = []
for k, (s, e) in enumerate(keep):
    L = e - s
    fc.append(f"[0:v]trim={s:.3f}:{e:.3f},setpts=PTS-STARTPTS[v{k}];"
              f"[0:a]atrim={s:.3f}:{e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={max(0, L - 0.012):.3f}:d=0.012[a{k}];")
fc.append("".join(f"[v{k}][a{k}]" for k in range(len(keep))) + f"concat=n={len(keep)}:v=1:a=1[vc][ac];[vc]{VF}[v];[ac]aresample={SR},loudnorm=I=-14:TP=-1.5[a]")
fpath = os.path.join(work, "cat.txt"); open(fpath, "w", encoding="utf-8").write("\n".join(fc))
cat = os.path.join(work, "cat.mp4")
subprocess.run([FF, "-v", "error", "-y", "-i", A.video, "-/filter_complex", fpath, "-map", "[v]", "-map", "[a]",
                "-c:v", "libx264", "-crf", "17", "-preset", "fast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", cat], check=True)

# ---------- 5. dời mốc thời gian chữ sang video đã cắt ----------
tu, off = [], 0.0
kw = {norm(x) for x in A.tu_khoa.split(",") if x.strip()}
for s, e in keep:
    for i, w in enumerate(words):
        if not bo[i] and s <= w["t"] < e:
            tu.append({"w": w["w"], "t": round(w["t"] - s + off, 3), "e": round(min(w["e"], e) - s + off, 3), "kw": norm(w["w"]) in kw})
    off += e - s

# ---------- 6. phụ đề kiểu Founder + logo + màn kết ----------
FS = ImageFont.truetype(font("dam"), 64)
pages, cur = [], []   # trang phụ đề: tối đa 6 chữ, ngắt ở dấu câu hoặc khi ngừng > 0.4 giây
for i, w in enumerate(tu):
    cur.append(w); gap = tu[i + 1]["t"] - w["e"] if i + 1 < len(tu) else 9
    cau_moi = i + 1 < len(tu) and tu[i + 1]["w"][:1].isupper() and len(cur) >= 2   # chữ hoa đầu câu sau
    if len(cur) >= 6 or w["w"][-1:] in ",.?!" or gap > 0.4 or cau_moi: pages.append(cur); cur = []
if cur: pages.append(cur)


def ve_trang(pg):
    toks = [(w["w"], w["kw"]) for w in pg]; n_kw = 0; lines, line = [], []
    for t, k in toks:   # xuống dòng khi quá 860px
        if k and n_kw < 2: n_kw += 1
        else: k = False
        test = " ".join(x for x, _ in line + [(t, k)])
        if line and FS.getlength(test) > 860: lines.append(line); line = []
        line.append((t, k))
    lines.append(line)
    lh = 84; img = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    for r, ln in enumerate(lines):
        x = (W - FS.getlength(" ".join(t for t, _ in ln))) / 2; y = 20 + r * lh
        for t, k in ln:
            d.text((x, y), t, font=FS, fill=TEAL if k else (255, 255, 255), stroke_width=6, stroke_fill=(12, 33, 89))
            x += FS.getlength(t + " ")
    return img


phu = os.path.join(work, "phu_de"); os.makedirs(phu, exist_ok=True)
lst = []
for p, pg in enumerate(pages):
    f = os.path.join(phu, f"p{p:03d}.png"); ve_trang(pg).save(f)
    end = min(pg[-1]["e"] + 0.3, pages[p + 1][0]["t"]) if p + 1 < len(pages) else pg[-1]["e"] + 0.4
    lst.append((f, pg[0]["t"], end))

badge = os.path.join(work, "logo.png"); D = 120
b = Image.new("RGBA", (D, D), (0, 0, 0, 0)); bd = ImageDraw.Draw(b); bd.ellipse((0, 0, D - 1, D - 1), fill=(255, 255, 255, 235))
ic = Image.open(logo("logo-3do-tron.png")).convert("RGBA").resize((96, 96), Image.LANCZOS); b.paste(ic, (12, 10), ic); b.save(badge)

inputs, chain, last = ["-i", cat, "-i", badge], f"[0:v][1:v]overlay={W - D - 40}:60[b0];", "b0"
for k, (f, s, e) in enumerate(lst):
    inputs += ["-i", f]; chain += f"[{last}][{k + 2}:v]overlay=0:{int(H * 0.70)}:enable='between(t,{s:.3f},{e:.3f})'[b{k + 1}];"; last = f"b{k + 1}"
fpath2 = os.path.join(work, "phu_de.txt"); open(fpath2, "w", encoding="utf-8").write(chain.rstrip(";"))
than = os.path.join(work, "than.mp4")
subprocess.run([FF, "-v", "error", "-y"] + inputs + ["-/filter_complex", fpath2, "-map", f"[{last}]", "-map", "0:a",
                "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy", than], check=True)

# màn kết 2,5 giây: nền xanh đậm, logo chữ, câu mời nhắn tin
END = 2.5
c = Image.new("RGB", (W, H)); d = ImageDraw.Draw(c)
for y in range(H):
    q = y / H; d.line([(0, y), (W, y)], fill=(int(21 - 9 * q), int(59 - 26 * q), int(151 - 62 * q)))
word = Image.open(logo("logo-3do-chu.png")).convert("RGBA"); word = word.resize((700, int(700 * word.height / word.width)), Image.LANCZOS)
d.rounded_rectangle((150, 700, 930, 700 + word.height + 90), 40, fill="white"); c.paste(word, (190, 745), word)
fk = ImageFont.truetype(font("rat_dam"), 70)
tw = d.textlength(A.ket, font=fk); d.text(((W - tw) / 2, 1080), A.ket, font=fk, fill="white")
d.rounded_rectangle((380, 1210, 700, 1222), 6, fill=TEAL)
kp = os.path.join(work, "ket.png"); c.save(kp); km = os.path.join(work, "ket.mp4")
subprocess.run([FF, "-v", "error", "-y", "-loop", "1", "-i", kp, "-f", "lavfi", "-i", f"anullsrc=r={SR}:cl=stereo", "-t", f"{END}",
                "-vf", f"fps={FPS},fade=in:0:6,format=yuv420p", "-c:v", "libx264", "-crf", "18", "-c:a", "aac", "-b:a", "192k", km], check=True)
ds = os.path.join(work, "noi.txt"); open(ds, "w", encoding="utf-8").write(f"file '{than}'\nfile '{km}'\n".replace("\\", "/"))
subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", ds, "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
print(f"XONG {out}  {off + END:.1f}s (gốc {dur:.1f}s), {len(keep)} đoạn, {len(pages)} trang phụ đề")
