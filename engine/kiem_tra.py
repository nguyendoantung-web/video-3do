# Soát một video đã dựng trước khi bàn giao: ghép 8 khung hình thành một ảnh, chép lại lời để so với kịch bản,
# đo độ to (LUFS) và độ dài. Không sửa video.
# Cách chạy: python kiem_tra.py <video.mp4> [--so-khung 8] [--khong-chep-loi]
# Ra: <video>_kiem-tra.jpg và <video>_kiem-tra.md cạnh video.
import argparse, json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg, ffprobe, font

ap = argparse.ArgumentParser(); ap.add_argument("video")
ap.add_argument("--so-khung", type=int, default=8); ap.add_argument("--khong-chep-loi", action="store_true")
A = ap.parse_args(); FF, FFP = ffmpeg(), ffprobe()
base = os.path.splitext(A.video)[0]

info = json.loads(subprocess.check_output([FFP, "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", A.video]))
dur = float(info["format"]["duration"]); v = [s for s in info["streams"] if s["codec_type"] == "video"][0]

# khung hình: giây 1, rải đều thân video, 1 giây cuối
n = A.so_khung; ts = [1.0] + [dur * k / (n - 1) for k in range(1, n - 1)] + [max(0, dur - 1.0)]
tw, th = 270, 480; sheet = Image.new("RGB", (tw * 4, (th + 36) * ((n + 3) // 4)), "white"); d = ImageDraw.Draw(sheet)
fs = ImageFont.truetype(font("dam"), 20)
for k, t in enumerate(ts):
    raw = subprocess.run([FF, "-v", "error", "-ss", f"{t:.2f}", "-i", A.video, "-frames:v", "1", "-vf", f"scale={tw}:{th}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    if len(raw) == tw * th * 3:
        x, y = (k % 4) * tw, (k // 4) * (th + 36); sheet.paste(Image.frombytes("RGB", (tw, th), raw), (x, y)); d.text((x + 6, y + th + 6), f"{t:.1f}s", font=fs, fill="black")
sheet.save(base + "_kiem-tra.jpg", quality=88)

# độ to
log = subprocess.run([FF, "-hide_banner", "-i", A.video, "-af", "loudnorm=print_format=json", "-f", "null", "-"], capture_output=True, text=True, errors="ignore").stderr
m = re.search(r'"input_i"\s*:\s*"([-\d.]+)"', log); lufs = float(m.group(1)) if m else None

md = [f"# Soát video: {os.path.basename(A.video)}", "", f"- Kích thước {v['width']}x{v['height']}, {dur:.1f} giây",
      f"- Độ to {lufs} LUFS (chuẩn 3Độ: -14 với video có người nói, -13 với video kiến thức; lệch quá 2 thì báo)",
      f"- Ảnh khung hình: {os.path.basename(base)}_kiem-tra.jpg"]
if not A.khong_chep_loi:
    from faster_whisper import WhisperModel
    pcm = subprocess.run([FF, "-v", "error", "-i", A.video, "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], capture_output=True, check=True).stdout
    audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(audio, language="vi", vad_filter=True)
    md += ["", "## Lời nghe được", ""] + [f"- {s.start:5.1f}s  {s.text.strip()}" for s in segs]
open(base + "_kiem-tra.md", "w", encoding="utf-8").write("\n".join(md))
print("XONG", base + "_kiem-tra.jpg", base + "_kiem-tra.md", f"{dur:.1f}s", lufs, "LUFS")
