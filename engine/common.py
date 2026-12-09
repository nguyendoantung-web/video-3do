# Phần dùng chung cho mọi script của bộ video 3Độ: tìm ffmpeg, font, logo và thư mục làm việc trên máy.
# Cấu hình từng máy nằm ở ~/.video-3do.json (skill cai-dat tạo). Thiếu khoá nào thì lấy giá trị mặc định bên dưới.
import glob, json, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")
CFG_PATH = os.path.join(os.path.expanduser("~"), ".video-3do.json")

MAC_DINH = {
    # nơi xuất video cuối; video đạt chuyển vào <thu_muc_xuat>/Hoan_thanh
    "thu_muc_xuat": "~/Video 3Do",
    # thư viện nhạc và ảnh miễn phí bản quyền (CC0): nhac/*.mp3, anh/*.jpg
    "thu_vien_cc0": "~/Video 3Do/_thu_vien_CC0",
    # thư mục ảnh mẫu nhân vật cho video AI (tên file ở anh_bo, anh_con bên dưới)
    "anh_mau": "~/Video 3Do/_anh_mau_nhan_vat",
    # nhạc nền mặc định cho video Bố dặn con gái (tên file trong thu_vien_cc0/nhac)
    "nhac_nen": "slow_world_ambient.mp3",
    # nơi để kịch bản .json: <thu_muc_kich_ban>/kien_thuc, <thu_muc_kich_ban>/bo_con
    "thu_muc_kich_ban": "~/Video 3Do/_kich_ban",
    # tên file ảnh mẫu nhân vật trong thư mục anh_mau
    "anh_bo": "bo_anh-mau-moi.jpg",
    "anh_con": "CONGAI.jpg",
}


def cau_hinh():
    cfg = dict(MAC_DINH)
    if os.path.exists(CFG_PATH):
        cfg.update(json.load(open(CFG_PATH, encoding="utf-8")))
    for k in ("thu_muc_xuat", "thu_vien_cc0", "anh_mau", "thu_muc_kich_ban"):   # ~ là thư mục người dùng
        cfg[k] = os.path.expanduser(cfg[k])
    return cfg


CFG = cau_hinh()
THU_MUC_XUAT = os.path.expanduser(os.environ.get("VIDEO_3DO_XUAT") or CFG["thu_muc_xuat"])   # biến môi trường dùng khi chạy thử
CC0 = CFG["thu_vien_cc0"]
ANH_MAU = CFG["anh_mau"]
NHAC_NEN = os.path.join(CC0, "nhac", CFG["nhac_nen"])
ANH_BO = os.path.join(ANH_MAU, CFG["anh_bo"])
ANH_CON = os.path.join(ANH_MAU, CFG["anh_con"])


def ffmpeg():
    """ffmpeg trên PATH, không có thì tìm bản cài bằng winget (gói Gyan.FFmpeg)."""
    p = shutil.which("ffmpeg")
    if p:
        return p
    g = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\ffmpeg-*\bin\ffmpeg.exe"))
    if g:
        return g[0]
    sys.exit("Chưa có ffmpeg. Chạy skill cai-dat (Windows: winget install Gyan.FFmpeg).")


def ffprobe():
    f = ffmpeg()
    p = os.path.join(os.path.dirname(f), "ffprobe" + (".exe" if f.lower().endswith(".exe") else ""))
    return p if os.path.exists(p) else (shutil.which("ffprobe") or sys.exit("Chưa có ffprobe."))


_FONT = {
    # tên gọi : (Windows, macOS)
    "dam": (r"C:\Windows\Fonts\segoeuib.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
    "rat_dam": (r"C:\Windows\Fonts\seguibl.ttf", "/System/Library/Fonts/Supplemental/Arial Black.ttf"),
    "thuong": (r"C:\Windows\Fonts\segoeui.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"),
    "phu_de": (r"C:\Windows\Fonts\bahnschrift.ttf", "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf"),
}


def font(ten):
    """Đường dẫn font có đủ dấu tiếng Việt. Không thấy font riêng thì lùi về font đậm."""
    for p in _FONT[ten]:
        if os.path.exists(p):
            return p
    for p in _FONT["dam"]:
        if os.path.exists(p):
            return p
    sys.exit(f"Không tìm thấy font '{ten}'. Cài font Segoe UI hoặc sửa _FONT trong engine/common.py.")


def logo(ten):
    """logo-3do-tron.png (biểu tượng), logo-3do-chu.png (chữ BA ĐỘ AGENCY), logo-3do-icon.png, logo-3do-ngang.png."""
    return os.path.join(ASSETS, ten)


if __name__ == "__main__":   # in cấu hình đang dùng để skill đọc
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    print(json.dumps(dict(CFG, thu_muc_xuat=THU_MUC_XUAT, ffmpeg=ffmpeg(), file_cau_hinh=CFG_PATH,
                          co_file_cau_hinh=os.path.exists(CFG_PATH)), ensure_ascii=False, indent=1))
