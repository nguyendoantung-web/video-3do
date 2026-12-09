# Dựng video kiến thức dạng đồ hoạ giải thích (nền trắng kẻ lưới, thẻ xanh nổi khối) cho page 3Độ Agency.
# Cách chạy:
#   python dung_video.py <kichban.json>                 -> dựng MP4 đầy đủ
#   python dung_video.py <kichban.json> --xem-truoc     -> chỉ xuất ảnh duyệt từng cảnh (nhanh, không tốn giọng đọc lại)
# Cần: ffmpeg, Python có edge-tts, pillow, numpy (skill cai-dat cài sẵn).
import asyncio, json, os, re, sys, math, shutil, subprocess, glob, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from common import *  # ffmpeg, ffprobe, font, logo, CC0, ANH_BO, ANH_CON, NHAC_NEN, THU_MUC_XUAT

W, H, FPS = 1080, 1920, 30
GAP = 0.25            # khoảng nghỉ giữa hai câu
LEAD = 0.15           # khoảng trống đầu video
TAIL = 1.4            # giữ màn kết sau câu cuối
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------- bộ màu 3Độ ----------
# Chỉ dùng 3 màu của logo và page dc3doagency: xanh 3370FF, xanh đậm 153B97 (chữ BA ĐỘ AGENCY), ngọc 00D4BD, trên nền trắng.
INK = (12, 33, 89)          # chữ đậm (xanh đậm sâu 0C2159)
BLUE = (51, 112, 255)       # xanh logo 3370FF
NAVY = (21, 59, 151)        # xanh đậm 153B97
TEAL = (0, 212, 189)        # chấm ngọc 00D4BD
TEAL_D = (0, 158, 141)
GREY = (163, 178, 214)      # chữ chưa đọc, xám pha xanh
MUTED = (86, 106, 160)
BG = (248, 251, 255)
GRID = (224, 234, 255)
CARD_EDGE = (204, 220, 255)
PLATE = (192, 211, 255)

FB = font("dam")
FK = font("rat_dam")
if not os.path.exists(FK): FK = FB
_fc = {}
def F(sz, black=False):
    k = (sz, black)
    if k not in _fc: _fc[k] = ImageFont.truetype(FK if black else FB, sz)
    return _fc[k]

def ffmpeg():
    p = shutil.which("ffmpeg")
    if p: return p
    g = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin\ffmpeg.exe"))
    if g: return g[0]
    sys.exit("Không tìm thấy ffmpeg")
FF = ffmpeg()

# ---------- tiện ích vẽ ----------
def ease_back(t):
    t = max(0.0, min(1.0, t)); c1 = 1.70158; c3 = c1 + 1
    return 1 + c3 * (t - 1) ** 3 + c1 * (t - 1) ** 2
def ease_out(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3

def tw(text, font):
    return font.getlength(text)

def spans(text, base, hi=BLUE):
    """'*chữ*' -> tô xanh. Trả về [(từ, màu)]"""
    out, on = [], False
    for part in re.split(r"(\*)", text):
        if part == "*": on = not on; continue
        for w in part.split():
            out.append((w, hi if on else base))
    return out

def wrap_words(words, font, maxw):
    lines, cur = [], []
    for w, c in words:
        test = " ".join(x for x, _ in cur + [(w, c)])
        if cur and tw(test, font) > maxw:
            lines.append(cur); cur = [(w, c)]
        else: cur.append((w, c))
    if cur: lines.append(cur)
    return lines

def draw_rich(d, cx, y, text, font, base=INK, maxw=900, align="center", lh=1.22, x0=None):
    lines = wrap_words(spans(text, base), font, maxw)
    sp = tw(" ", font); asc = font.size * lh
    for i, ln in enumerate(lines):
        width = sum(tw(w, font) for w, _ in ln) + sp * (len(ln) - 1)
        x = cx - width / 2 if align == "center" else x0
        for w, c in ln:
            d.text((x, y + i * asc), w, font=font, fill=c); x += tw(w, font) + sp
    return len(lines) * asc

def rich_height(text, font, maxw, lh=1.22):
    return len(wrap_words(spans(text, INK), font, maxw)) * font.size * lh

def shadow(layer, box, r, blur=22, alpha=46, dy=22):
    x0, y0, x1, y1 = box
    pad = blur * 3
    sh = Image.new("L", (int(x1 - x0) + pad * 2, int(y1 - y0) + pad * 2), 0)
    ImageDraw.Draw(sh).rounded_rectangle((pad, pad, pad + x1 - x0, pad + y1 - y0), r, fill=alpha)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    col = Image.new("RGBA", sh.size, (40, 90, 210, 0)); col.putalpha(sh)
    layer.alpha_composite(col, (int(x0 - pad), int(y0 - pad + dy)))

def card(layer, box, r=30, active=False, dim=False, edge=None):
    x0, y0, x1, y1 = [int(v) for v in box]
    shadow(layer, box, r, alpha=30 if dim else 50)
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((x0, y0 + 10, x1, y1 + 10), r, fill=PLATE)                 # đế nổi khối
    d.rounded_rectangle((x0, y0, x1, y1), r, fill=(255, 255, 255),
                        outline=edge or (BLUE if active else CARD_EDGE), width=5 if active else 3)
    # vệt sáng phía trên cho cảm giác kính
    d.rounded_rectangle((x0 + 10, y0 + 8, x1 - 10, y0 + 8 + max(8, (y1 - y0) // 7)), r // 2, fill=(250, 252, 255))

def pill(text, size=40, fill=BLUE, fg=(255, 255, 255), plate=None, padx=44, h=None, angle=0):
    f = F(size)
    w = int(tw(text, f) + padx * 2); h = h or int(size * 2.1)
    im = Image.new("RGBA", (w + 80, h + 80), (0, 0, 0, 0))
    shadow(im, (40, 40, 40 + w, 40 + h), h // 2, blur=14, alpha=60, dy=14)
    d = ImageDraw.Draw(im)
    plate = plate or tuple(max(0, int(c * 0.72)) for c in fill)
    d.rounded_rectangle((40, 48, 40 + w, 48 + h), h // 2, fill=plate)
    d.rounded_rectangle((40, 40, 40 + w, 40 + h), h // 2, fill=fill)
    bb = f.getbbox(text)
    d.text((40 + (w - tw(text, f)) / 2, 40 + (h - (bb[3] + bb[1])) / 2), text, font=f, fill=fg)
    if angle: im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    return im

def badge(d, x, y, n, s=56, fill=BLUE):
    d.rounded_rectangle((x, y, x + s, y + s), 14, fill=fill)
    f = F(int(s * 0.62)); t = str(n); bb = f.getbbox(t)
    d.text((x + (s - (bb[2] - bb[0])) / 2 - bb[0], y + (s - (bb[3] - bb[1])) / 2 - bb[1]), t, font=f, fill=(255, 255, 255))

# ---------- nền ----------
def make_bg():
    bg = Image.new("RGB", (W, H), BG); d = ImageDraw.Draw(bg)
    for x in range(0, W, 108): d.line((x, 0, x, H), fill=GRID, width=2)
    for y in range(0, H, 108): d.line((0, y, W, y), fill=GRID, width=2)
    glow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(glow).ellipse((W * 0.05, H * 0.50, W * 0.95, H * 0.80), fill=120)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    bg = Image.composite(Image.new("RGB", (W, H), (220, 233, 255)), bg, glow)
    return bg.convert("RGBA")

# ---------- vùng hình (layer cao 1000px, đặt tại y=VY) ----------
VY, VH = 470, 1000
CY = 520   # tâm dọc trong layer

def list_full(items, ring=False):
    L = Image.new("RGBA", (W, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    n = len(items); ch, gap, cw = 108, 30, 660
    top = CY - (n * ch + (n - 1) * gap) / 2; x0 = (W - cw) / 2 + 30
    d.line((x0 - 44, top + ch / 2, x0 - 44, top + (n - 1) * (ch + gap) + ch / 2), fill=BLUE, width=5)
    for i, it in enumerate(items):
        y = top + i * (ch + gap)
        d.ellipse((x0 - 53, y + ch / 2 - 9, x0 - 35, y + ch / 2 + 9), fill=BLUE)
        card(L, (x0, y, x0 + cw, y + ch), r=24); d = ImageDraw.Draw(L)
        badge(d, x0 + 26, y + (ch - 58) / 2, i + 1, 58)
        f = F(46); d.text((x0 + 108, y + ch / 2 - 30), it, font=f, fill=INK)
    box = (x0 - 60, top, x0 + cw, top + n * ch + (n - 1) * gap)
    return L, box

def list_compact(items, active):
    L = Image.new("RGBA", (W, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    n = len(items); ch, gap, cw = 78, 18, 360
    top = CY - (n * ch + (n - 1) * gap) / 2; x0 = 56
    for i, it in enumerate(items):
        y = top + i * (ch + gap); act = i == active
        card(L, (x0, y, x0 + cw, y + ch), r=18, active=act, dim=not act); d = ImageDraw.Draw(L)
        badge(d, x0 + 16, y + (ch - 42) / 2, i + 1, 42, fill=BLUE if act else (160, 186, 240))
        f = F(30); t = it
        while tw(t, f) > cw - 90 and len(t) > 3: t = t[:-2] + "…"
        d.text((x0 + 72, y + ch / 2 - 21), t, font=f, fill=INK if act else GREY)
    return L

def side_card(L, cx, label, value, w=560, h=400):
    x0, y0 = cx - w / 2, CY - h / 2
    card(L, (x0, y0, x0 + w, y0 + h), r=34); d = ImageDraw.Draw(L)
    fl, fv = F(38), F(84, True)
    hv = rich_height(value, fv, w - 70, 1.12); hl = rich_height(label, fl, w - 70)
    yy = y0 + (h - hv - hl - 24) / 2
    draw_rich(d, cx, yy, label, fl, base=MUTED, maxw=w - 70)
    draw_rich(d, cx, yy + hl + 24, value, fv, base=BLUE, maxw=w - 70, lh=1.12)
    return (x0, y0, x0 + w, y0 + h)

def ring_layer(box, grow=0.62):
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    r = max(box[2] - box[0], box[3] - box[1]) * grow
    L = Image.new("RGBA", (W, VH), (0, 0, 0, 0))
    ImageDraw.Draw(L).ellipse((cx - r, cy - r, cx + r, cy + r), outline=TEAL + (240,), width=6)
    return L

def at_layer(img, cx, cy):
    L = Image.new("RGBA", (W, VH), (0, 0, 0, 0))
    L.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))
    return L

def build_visual(v, beat_dur):
    """Trả về: base(layer tĩnh), extras[(layer, thời điểm hiện theo giây)], dyn(hàm vẽ theo thời gian hoặc None)"""
    t = v.get("type", "chip"); extras = []; dyn = None
    base = Image.new("RGBA", (W, VH), (0, 0, 0, 0))
    def stage(frac): return beat_dur * frac
    if t == "chip":
        p = pill(v["text"], size=v.get("size", 52))
        base = at_layer(p, W / 2, CY)
        box = (W / 2 - p.width / 2, CY - p.height / 2, W / 2 + p.width / 2, CY + p.height / 2)
    elif t == "list":
        if v.get("active") is None:
            base, box = list_full(v["items"])
        else:
            base = list_compact(v["items"], v["active"])
            box = side_card(base, 750, v.get("label", ""), v.get("value", ""))
    elif t == "stat":
        box = side_card(base, W / 2, v.get("label", ""), v.get("value", ""), w=660, h=420)
    elif t == "compare":
        d = ImageDraw.Draw(base); w, h = 430, 460
        for k, (side, cx) in enumerate(((v["left"], 285), (v["right"], 795))):
            x0, y0 = cx - w / 2, CY - h / 2
            card(base, (x0, y0, x0 + w, y0 + h), r=34, active=(k == 1)); d = ImageDraw.Draw(base)
            draw_rich(d, cx, y0 + 70, side["title"], F(40), base=MUTED, maxw=w - 60)
            draw_rich(d, cx, y0 + 200, side["value"], F(68, True), base=(GREY if k == 0 else BLUE), maxw=w - 50, lh=1.1)
        p = pill("vs", size=34, fill=NAVY)
        base.alpha_composite(p, (int(W / 2 - p.width / 2), int(CY - p.height / 2)))
        box = (70, CY - h / 2, W - 70, CY + h / 2)
    elif t == "split":
        p = pill(v["chip"], size=46); cy_chip = CY - 300
        base = at_layer(p, W / 2, cy_chip)
        L2 = Image.new("RGBA", (W, VH), (0, 0, 0, 0)); d = ImageDraw.Draw(L2)
        w, h = 430, 230
        for k, (txt, cx) in enumerate(((v["left"], 285), (v["right"], 795))):
            pts = []
            for i in range(41):
                s = i / 40; x = W / 2 + (cx - W / 2) * (3 * s * s - 2 * s * s * s)
                y = cy_chip + 50 + (CY + 40 - cy_chip - 50) * s
                pts.append((x, y))
            d.line(pts, fill=BLUE, width=5)
            x0, y0 = cx - w / 2, CY + 40
            card(L2, (x0, y0, x0 + w, y0 + h), r=30, active=(k == 1)); d = ImageDraw.Draw(L2)
            hh = rich_height(txt, F(44), w - 60)
            draw_rich(d, cx, y0 + (h - hh) / 2, txt, F(44), base=INK, maxw=w - 60)
        extras.append((L2, stage(0.25)))
        box = (70, cy_chip - 60, W - 70, CY + 40 + h)
    elif t == "gauge":
        lvl0, lvl1 = v.get("from", 0.15), v.get("level", 0.8)
        tx, tt, tb = 700, CY - 290, CY + 290
        d = ImageDraw.Draw(base)
        if v.get("top"): d.text((tx - tw(v["top"], F(32)) / 2, tt - 70), v["top"], font=F(32), fill=INK)
        if v.get("text"):
            draw_rich(d, 0, CY - rich_height(v["text"], F(50), 400) / 2, v["text"], F(50), base=INK, maxw=400, align="left", x0=90)
        shadow(base, (tx - 90, tt, tx + 90, tb), 90)
        d = ImageDraw.Draw(base)
        d.rounded_rectangle((tx - 90, tt, tx + 90, tb), 90, fill=(236, 243, 255), outline=CARD_EDGE, width=4)
        for i in range(1, 5):
            y = tt + (tb - tt) * i / 5; d.line((tx + 50, y, tx + 78, y), fill=(190, 205, 235), width=3)
        def dyn(L, tsec):
            p = ease_out(tsec / 0.9); lv = lvl0 + (lvl1 - lvl0) * p
            dd = ImageDraw.Draw(L); top = tb - 22 - (tb - tt - 44) * lv
            dd.rounded_rectangle((tx - 66, top, tx + 66, tb - 22), 66, fill=BLUE)
            dd.rounded_rectangle((tx - 50, top + 14, tx - 30, tb - 50), 10, fill=(120, 165, 255))
        box = (tx - 90, tt, tx + 90, tb)
    elif t == "cta":
        return build_cta(v, beat_dur)
    else:
        raise ValueError("Kiểu hình chưa hỗ trợ: " + t)

    bx = (box[0] + box[2]) / 2 if t in ("list", "stat") else W / 2
    by = box[3]
    if v.get("tag"):
        extras.append((at_layer(pill(v["tag"], size=36), bx, by + 85), stage(v.get("tag_at", 0.35))))
    if v.get("warn"):
        wp = pill(v["warn"], size=38, fill=TEAL, fg=INK, plate=TEAL_D, angle=4)
        extras.append((at_layer(wp, bx - 30, by + (190 if v.get("tag") else 90)), stage(v.get("warn_at", 0.6))))
    if v.get("ring"):
        extras.append((ring_layer(box), stage(v.get("ring_at", 0.45))))
    return base, extras, dyn

def build_cta(v, beat_dur):
    """Màn kết mời nhắn tin: thẻ xanh đậm Ba Độ Agency + nút 'Nhắn tin tư vấn' được bấm, đổi sang 'Đã gửi tin nhắn'."""
    base = Image.new("RGBA", (W, VH), (0, 0, 0, 0))
    w, h = 780, 320; x0, y0 = (W - w) / 2, CY - 340
    shadow(base, (x0, y0, x0 + w, y0 + h), 30, alpha=90)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle((x0, y0 + 10, x0 + w, y0 + h + 10), 32, fill=(8, 22, 64))
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 32, fill=NAVY)
    d.rounded_rectangle((x0, y0, x0 + 14, y0 + h), 7, fill=TEAL)                       # vạch ngọc bên trái
    d.text((x0 + 48, y0 + 40), v.get("kicker", "TƯ DUY QUẢNG CÁO · 3 ĐỘ AGENCY"), font=F(24), fill=(150, 236, 224))
    fh = F(74, True); handle = v.get("handle", "Ba Độ Agency")
    while tw(handle, fh) > w - 230 and fh.size > 44: fh = F(fh.size - 2, True)
    d.text((x0 + 44, y0 + 84), handle, font=fh, fill=(255, 255, 255))
    d.text((x0 + 48, y0 + 206), v.get("sub", "Nhắn tin: m.me/dc3doagency"), font=F(32), fill=(214, 226, 255))
    logo = os.path.join(ASSETS, "logo-3do-icon.png")
    if os.path.exists(logo):   # logo trên nền trắng tròn như ảnh đại diện page
        lg = Image.open(logo).convert("RGBA"); lg.thumbnail((92, 92))
        cx, cy = x0 + w - 110, y0 + h / 2
        d.ellipse((cx - 72, cy - 72, cx + 72, cy + 72), fill=(255, 255, 255), outline=BLUE, width=5)
        base.alpha_composite(lg, (int(cx - lg.width / 2), int(cy - lg.height / 2)))
    by = y0 + h + 160
    t1, t2 = v.get("button", "Nhắn tin tư vấn"), v.get("button_done", "Đã gửi tin nhắn")
    dw = tw(t1, F(44)) - tw(t2, F(44))     # hai nút bằng chiều rộng để nút sau che kín nút trước
    b1 = pill(t1, size=44, padx=44 + max(0, -dw) / 2)
    b2 = pill(t2, size=44, fill=TEAL, fg=INK, plate=TEAL_D, padx=44 + max(0, dw) / 2)
    extras = [(at_layer(b1, W / 2, by), 0.0), (at_layer(b2, W / 2, by), beat_dur * 0.55)]
    def dyn(L, tsec):   # con trỏ chuột di tới nút rồi bấm
        p = ease_out(tsec / (beat_dur * 0.5)); cx = W / 2 + 260 - 220 * p; cy = by + 190 - 160 * p
        dd = ImageDraw.Draw(L)
        pts = [(cx, cy), (cx, cy + 58), (cx + 15, cy + 44), (cx + 27, cy + 70), (cx + 38, cy + 65), (cx + 26, cy + 40), (cx + 46, cy + 40)]
        dd.polygon(pts, fill=INK, outline=(255, 255, 255))
    return base, extras, dyn

# ---------- chữ ----------
def headline_img(head):
    L = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if not head: return L
    a = head[0]; b = head[1] if len(head) > 1 else ""
    f1, f2 = F(62), F(74, True)
    while tw(a, f1) > W - 120 and f1.size > 40: f1 = F(f1.size - 2)
    while tw(b, f2) > W - 100 and f2.size > 44: f2 = F(f2.size - 2, True)
    d.text(((W - tw(a, f1)) / 2, 40), a, font=f1, fill=NAVY)
    d.text(((W - tw(b, f2)) / 2, 40 + f1.size * 1.25), b, font=f2, fill=BLUE)
    return L

def caption_img(words, k):
    L = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    f = F(48); maxw = W - 150
    lines = wrap_words([(w, None) for w in words], f, maxw)
    sp = tw(" ", f); idx = 0; y = 20 + (2 - min(len(lines), 2)) * 30
    for ln in lines[:3]:
        width = sum(tw(w, f) for w, _ in ln) + sp * (len(ln) - 1); x = (W - width) / 2
        for w, _ in ln:
            d.text((x, y), w, font=f, fill=INK if idx < k else GREY); x += tw(w, f) + sp; idx += 1
        y += 62
    return L

def brand_mark():
    p = os.path.join(ASSETS, "logo-3do-ngang.png")
    if not os.path.exists(p): return None
    im = Image.open(p).convert("RGBA"); im.thumbnail((230, 60))
    a = im.split()[3].point(lambda v: int(v * 0.85)); im.putalpha(a)
    return im

# ---------- giọng đọc ----------
async def synth(text, voice, rate, pitch):
    import edge_tts
    c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, boundary="WordBoundary")
    audio, words = bytearray(), []
    async for ch in c.stream():
        if ch["type"] == "audio": audio += ch["data"]
        elif ch["type"] == "WordBoundary": words.append(ch["offset"] / 1e7)
    if not audio: raise RuntimeError("không có tiếng")
    return bytes(audio), words

def tts_all(cfg, work):
    voice, rate, pitch = cfg.get("voice", "vi-VN-NamMinhNeural"), cfg.get("rate", "+23%"), cfg.get("pitch", "-2Hz")
    res = []
    for i, b in enumerate(cfg["beats"]):
        key = hashlib.md5(f"{b['say']}|{voice}|{rate}|{pitch}".encode()).hexdigest()[:10]
        mp3, js = os.path.join(work, f"c{i:02d}_{key}.mp3"), os.path.join(work, f"c{i:02d}_{key}.json")
        if not (os.path.exists(js) and os.path.getsize(mp3) > 1000):
            for k in range(12):
                try:
                    a, wds = asyncio.run(synth(b["say"], voice, rate, pitch)); break
                except Exception as e:
                    print("  thử lại giọng đọc:", type(e).__name__); import time; time.sleep(min(30, 4 * (k + 1)))
            else: sys.exit("edge-tts lỗi liên tục, kiểm tra mạng")
            open(mp3, "wb").write(a); json.dump(wds, open(js, "w"))
        pcm = subprocess.run([FF, "-v", "error", "-i", mp3, "-f", "s16le", "-ac", "1", "-ar", "24000", "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
        # cắt lặng đầu/cuối
        nz = np.where(np.abs(x) > 0.01)[0]
        s0 = max(0, nz[0] - 600) if len(nz) else 0; s1 = min(len(x), nz[-1] + 1200) if len(nz) else len(x)
        wds = [max(0.0, t - s0 / 24000) for t in json.load(open(js))]
        res.append((x[s0:s1], wds))
        print(f"  câu {i+1}: {len(x[s0:s1])/24000:.1f}s")
    return res

def pop_sfx(sr=24000):
    t = np.arange(int(sr * 0.09)) / sr
    return (np.sin(2 * np.pi * (900 - 2500 * t) * t) * np.exp(-t * 45) * 0.10).astype(np.float32)

# ---------- dựng ----------
def plan(cfg, voices):
    beats, cur = [], LEAD
    for i, (b, (x, wds)) in enumerate(zip(cfg["beats"], voices)):
        d = len(x) / 24000; last = i == len(cfg["beats"]) - 1
        dur = d + (TAIL if last else GAP)
        beats.append(dict(cfg=b, start=cur, voice_len=d, dur=dur, words=wds)); cur += dur
    return beats, cur

THU_MUC_RA = THU_MUC_XUAT

def khong_dau(s):
    import unicodedata
    s = s.replace("đ", "d").replace("Đ", "D")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    w = re.sub(r"[^A-Za-z0-9]+", " ", s).split()
    return "-".join(w).capitalize() if w else "Video"

def ten_file_ra(cfg):
    """Tên chuẩn: <ngày sản xuất YYYY-MM-DD>_<Noi-dung-khong-dau>.mp4 trong thư mục xuất bản.
    Ngày lấy từ trường 'ngay' (nếu có) hoặc ngày dựng; nội dung lấy từ 'ten_file' hoặc 'title'."""
    import datetime
    if cfg.get("out"): return cfg["out"]
    ngay = cfg.get("ngay") or datetime.date.today().isoformat()
    ten = khong_dau(cfg.get("ten_file") or cfg.get("title", "Video"))
    return f"{cfg.get('thu_muc_ra', THU_MUC_RA)}/{ngay}_{ten}.mp4"

def render(cfg_path, preview=False):
    cfg = json.load(open(cfg_path, encoding="utf-8"))
    work = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), "_tam_" + os.path.splitext(os.path.basename(cfg_path))[0])
    os.makedirs(work, exist_ok=True)
    print("1/3 Giọng đọc"); voices = tts_all(cfg, work)
    beats, total = plan(cfg, voices)
    print(f"   tổng {total:.1f}s, {len(beats)} câu")

    bg = make_bg(); mark = brand_mark() if cfg.get("logo_goc", True) else None
    if mark: bg.alpha_composite(mark, ((W - mark.width) // 2, 92))
    head = None
    for b in beats:
        head = b["cfg"].get("head", head); b["head_img"] = headline_img(head)
        b["head_changed"] = b["cfg"].get("head") is not None
        b["vis"] = build_visual(b["cfg"]["vis"], b["dur"])
        b["say_words"] = b["cfg"]["say"].replace("*", "").split()

    def frame(t):
        bi = max(i for i, b in enumerate(beats) if b["start"] <= t + 1e-6) if t >= beats[0]["start"] else 0
        b = beats[bi]; lt = max(0.0, t - b["start"])
        im = bg.copy()
        # tiêu đề
        ha = ease_out(lt / 0.25) if b["head_changed"] else 1.0
        hi = b["head_img"]
        if ha < 1: hi = hi.copy(); hi.putalpha(hi.split()[3].point(lambda v: int(v * ha)))
        im.alpha_composite(hi, (0, int(185 + 18 * (1 - ha))))
        # hình
        base, extras, dyn = b["vis"]
        V = base.copy()
        for L, at in extras:
            if lt >= at:
                a = ease_out((lt - at) / 0.18)
                if a < 1: L = L.copy(); L.putalpha(L.split()[3].point(lambda v: int(v * a)))
                V.alpha_composite(L, (0, int(22 * (1 - a))))
        if dyn: dyn(V, lt)
        s = (0.90 + 0.10 * ease_back(lt / 0.38)) * (1 + 0.025 * lt / b["dur"])
        a = ease_out(lt / 0.15)
        if abs(s - 1) > 1e-3:
            nw, nh = int(W * s), int(VH * s)
            V = V.resize((nw, nh), Image.BILINEAR)
            ox, oy = (W - nw) // 2, VY + (VH - nh) // 2
        else: ox, oy = 0, VY
        if a < 1: V.putalpha(V.split()[3].point(lambda v: int(v * a)))
        im.alpha_composite(V, (ox, oy))
        # phụ đề
        ws = b["words"]; n = len(b["say_words"])
        spoken = sum(1 for w in ws if w <= lt + 0.05)
        if lt >= b["voice_len"] - 0.1 or (ws and spoken == len(ws) and lt > ws[-1] + 0.2): k = n
        else: k = min(n - 1, round(n * spoken / max(1, len(ws))))
        key = (bi, k)
        if key not in cap_cache: cap_cache[key] = caption_img(b["say_words"], k)
        im.alpha_composite(cap_cache[key], (0, 1530))
        return im.convert("RGB")
    cap_cache = {}

    out_mp4 = ten_file_ra(cfg)
    if preview:
        print("2/3 Ảnh duyệt từng cảnh")
        thumbs = [frame(b["start"] + b["dur"] * 0.8).resize((360, 640)) for b in beats]
        cols = 5; rows = math.ceil(len(thumbs) / cols)
        sheet = Image.new("RGB", (cols * 360, rows * 640), (255, 255, 255))
        for i, t in enumerate(thumbs): sheet.paste(t, ((i % cols) * 360, (i // cols) * 640))
        p = os.path.splitext(out_mp4)[0] + "_xem-truoc.jpg"; sheet.save(p, quality=88); print("   ->", p); return p

    print("2/3 Âm thanh")
    sr = 24000; audio = np.zeros(int((total + 0.5) * sr), np.float32); pop = pop_sfx()
    for b, (x, _) in zip(beats, voices):
        s = int(b["start"] * sr); audio[s:s + len(x)] += x
        if cfg.get("tieng_pop", True):
            for at in [0.0] + [at for _, at in b["vis"][1] if at > 0]:
                p0 = int((b["start"] + at) * sr); audio[p0:p0 + len(pop)] += pop[: len(audio) - p0]
    if cfg.get("music") and os.path.exists(cfg["music"]):
        pcm = subprocess.run([FF, "-v", "error", "-stream_loop", "-1", "-i", cfg["music"], "-t", str(total + 0.5),
                              "-f", "s16le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True).stdout
        m = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768 * cfg.get("music_vol", 0.08)
        audio[:len(m)] += m[:len(audio)]
    audio = np.clip(audio, -1, 1)
    wav = os.path.join(work, "tieng.wav")
    import wave
    with wave.open(wav, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes((audio * 32767).astype(np.int16).tobytes())

    print("3/3 Hình", flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    nfr = int(total * FPS)
    p = subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-af", "loudnorm=I=-13:TP=-1.0:LRA=9", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_mp4], stdin=subprocess.PIPE)
    for f in range(nfr):
        p.stdin.write(frame(f / FPS).tobytes())
        if f % 150 == 0: print(f"   {f}/{nfr}", flush=True)
    p.stdin.close(); p.wait()
    print("Xong:", out_mp4); return out_mp4

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__ or "python dung_video.py <kichban.json> [--xem-truoc]")
    render(sys.argv[1], preview="--xem-truoc" in sys.argv)
