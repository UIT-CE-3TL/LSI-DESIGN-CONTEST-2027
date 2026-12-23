"""Sinh dữ liệu GIẢ để chạy thử toàn bộ quy trình khi chưa quay được video thật.

Chạy (trong class2_money/):
    python model/du_lieu/make_synthetic.py                 # data/class2_money/synthetic.npz + ảnh PNG tập test
    python model/du_lieu/make_synthetic.py --videos 1      # ít video hơn, chạy nhanh

"Tờ tiền" ở đây chỉ là hình chữ nhật tô màu, có sọc, hình khối và con số mệnh giá. KHÔNG mô phỏng hình in của
tiền thật. Mục đích duy nhất: chứng minh code chạy đúng từ đầu đến cuối (dữ liệu -> huấn luyện -> lượng tử hóa ->
golden -> .mem -> Pi). Điểm số trên dữ liệu giả không nói gì về dữ liệu thật.

Dữ liệu giả có ĐÚNG cấu trúc của dữ liệu thật (prepare_single.py), để kiểm tra luôn cách chia tập:
    - mỗi "video" là một tờ (hoặc nền), 16 khung liên tiếp, tờ trôi và xoay dần như khi người giơ tay;
    - mỗi mệnh giá có 6 tờ khác nhau (t01..t06: lệch màu, cũ/mới khác nhau);
    - 4 buổi quay b01..b04 (nền, ánh sáng khác nhau); buổi b04 (tập test) tối hơn và nền khác hẳn;
    - chia theo tờ VÀ theo buổi: t01–t04 ở b01, b02 -> train; t05 ở b03 -> val; t06 ở b04 -> test.
Hai mệnh giá 20.000 và 500.000 được cố ý cho màu gần nhau, giống cặp dễ nhầm ngoài đời.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import config

R = 2 * config.STORE_SIZE            # vẽ ở 192x192 rồi thu về 96 cho mịn
FRAMES = 16                          # số khung mỗi video
# Màu nền của từng lớp (RGB), lớp 0 không dùng. 20.000 và 500.000 cố ý gần nhau.
BASE = [None, (150, 95, 170), (140, 100, 70), (60, 80, 150), (175, 165, 85), (70, 120, 190),
        (175, 85, 115), (70, 145, 95), (185, 95, 70), (85, 135, 180)]
LENGTH_MM = [0, 134, 134, 134, 132, 136, 140, 144, 148, 152]
SESSIONS = {"b01": ("train", 1.00, 0), "b02": ("train", 0.85, 1), "b03": ("val", 0.95, 2), "b04": ("test", 0.65, 3)}
NOTE_SPLIT = {"t01": "train", "t02": "train", "t03": "train", "t04": "train", "t05": "val", "t06": "test"}
CONDS = ["phang", "gap", "che", "toi", "choi", "mo"]


def font(size):
    return ImageFont.load_default(size=size)


def draw_note(cls, side, note_rng):
    """Vẽ một mặt của tờ tiền giả: ảnh RGBA. note_rng cố định theo (lớp, mã tờ) nên cùng một tờ luôn giống nhau."""
    h = 66
    w = int(h * LENGTH_MM[cls] / 65)
    tint = note_rng.integers(-18, 19, 3)
    base = tuple(int(np.clip(c + t, 0, 255)) for c, t in zip(BASE[cls], tint))
    img = Image.new("RGBA", (w, h), base + (255,))
    d = ImageDraw.Draw(img)
    dark = tuple(int(c * 0.6) for c in base)
    light = tuple(int(c + (255 - c) * 0.5) for c in base)
    step = 6 + cls % 4                                        # sọc đặc trưng từng lớp
    for x in range(-h, w, step):
        d.line([(x, 0), (x + h * (0.3 + 0.1 * (cls % 3)), h)], fill=dark + (90,), width=1)
    if side == 0:                                             # mặt trước: "chân dung" giống nhau ở mọi lớp
        d.ellipse([w - 34, 10, w - 8, h - 10], fill=light + (255,), outline=dark + (255,))
        d.text((8, 6), f"{config.DENOMS[cls]:,}".replace(",", "."), fill=dark + (255,), font=font(15))
        d.text((8, h - 22), config.CLASSES[cls], fill=(250, 250, 250, 255), font=font(13))
    else:                                                     # mặt sau: hình khối riêng từng lớp
        n = 3 + cls % 5
        cx, cy, r = w * 0.4, h * 0.5, h * 0.33
        pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
        d.polygon(pts, fill=light + (255,), outline=dark + (255,))
        d.text((w - 46, 6), str(config.DENOMS[cls] // 1000) + "K", fill=dark + (255,), font=font(14))
    d.rectangle([0, 0, w - 1, h - 1], outline=dark + (255,), width=2)
    wear = note_rng.uniform(0, 1)                             # tờ cũ: nhạt màu + vết bẩn + nếp nhàu
    arr = np.asarray(img).astype(np.float32)
    gray = arr[..., :3].mean(-1, keepdims=True)
    arr[..., :3] = arr[..., :3] * (1 - 0.35 * wear) + gray * 0.35 * wear
    img = Image.fromarray(arr.clip(0, 255).astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(img)
    for _ in range(int(wear * 6)):
        x0, y0 = note_rng.integers(0, w), note_rng.integers(0, h)
        d.line([(x0, y0), (x0 + note_rng.integers(-30, 30), y0 + note_rng.integers(-30, 30))],
               fill=(40, 40, 40, 70), width=1)
    return img


def background(style, rng, gain):
    """Nền R x R theo kiểu của buổi quay: 0 tường trơn, 1 bàn gỗ sọc, 2 vải hoa văn, 3 chợ rối (tối)."""
    a = np.zeros((R, R, 3), np.float32)
    if style == 0:
        a[:] = rng.uniform(150, 220, 3)
    elif style == 1:
        base = rng.uniform(90, 160, 3)
        a[:] = base * (0.85 + 0.15 * np.sin(np.arange(R) / rng.uniform(3, 9)))[None, :, None]
    elif style == 2:
        a[:] = rng.uniform(60, 200, 3)
        img = Image.fromarray(a.astype(np.uint8))
        d = ImageDraw.Draw(img)
        for _ in range(25):
            x, y, r = rng.integers(0, R), rng.integers(0, R), rng.integers(5, 18)
            d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(v) for v in rng.integers(0, 255, 3)))
        a = np.asarray(img).astype(np.float32)
    else:
        img = Image.fromarray(np.full((R, R, 3), 70, np.uint8))
        d = ImageDraw.Draw(img)
        for _ in range(40):
            x, y = rng.integers(-20, R), rng.integers(-20, R)
            d.rectangle([x, y, x + rng.integers(10, 60), y + rng.integers(10, 60)],
                        fill=tuple(int(v) for v in rng.integers(20, 230, 3)))
        a = np.asarray(img).astype(np.float32)
    a += rng.normal(0, 6, a.shape)
    return np.clip(a * gain, 0, 255)


def distractor(rng):
    """Vật không phải tiền cho video nền: tờ giấy trắng có dòng chữ, thẻ nhựa, hoặc không có gì."""
    k = rng.integers(0, 3)
    if k == 0:
        return None
    if k == 1:
        img = Image.new("RGBA", (110, 70), (235, 235, 225, 255))
        d = ImageDraw.Draw(img)
        for y in range(10, 64, 9):
            d.line([(8, y), (100, y)], fill=(90, 90, 90, 255), width=1)
        return img
    col = tuple(int(v) for v in rng.integers(30, 230, 3)) + (255,)
    img = Image.new("RGBA", (86, 54), col)
    ImageDraw.Draw(img).rectangle([8, 8, 30, 26], fill=(210, 180, 60, 255))
    return img


def render_frame(note_img, t, path, rng, gain, cond, bg):
    """Một khung: dán tờ (đã xoay, co giãn) lên nền, thêm tay, che, chói, mờ theo điều kiện của video."""
    canvas = Image.fromarray(bg.astype(np.uint8)).convert("RGBA")
    if note_img is not None:
        img = note_img
        if cond == "gap":                                     # gấp đôi: chỉ còn một nửa, có vệt bóng
            w, h = img.size
            img = img.crop((0, 0, w // 2 + 4, h))
            ImageDraw.Draw(img).rectangle([w // 2 - 6, 0, w // 2 + 4, h], fill=(0, 0, 0, 60))
        ang, scale, cx, cy = (p0 + (p1 - p0) * t for p0, p1 in path)
        w, h = img.size
        img = img.resize((max(8, int(w * scale)), max(8, int(h * scale))), Image.BILINEAR)
        img = img.rotate(ang, expand=True, resample=Image.BILINEAR)
        canvas.alpha_composite(img, (int(cx - img.size[0] / 2), int(cy - img.size[1] / 2)))
        d = ImageDraw.Draw(canvas)                            # ngón tay cầm tờ ở mép dưới
        skin = (int(rng.uniform(170, 225)), int(rng.uniform(120, 170)), int(rng.uniform(90, 140)), 255)
        fx = int(cx + rng.uniform(-30, 30))
        d.rounded_rectangle([fx - 14, int(cy + 10), fx + 14, R + 10], radius=12, fill=skin)
        if cond == "che":
            ox, oy = int(cx + rng.uniform(-40, 40)), int(cy + rng.uniform(-25, 25))
            d.ellipse([ox - 22, oy - 16, ox + 22, oy + 16], fill=skin)
    a = np.asarray(canvas.convert("RGB")).astype(np.float32)
    g = gain * (0.45 if cond == "toi" else 1.0) * rng.uniform(0.9, 1.1)
    a = a * g
    if cond == "choi":                                        # vệt chói trên tiền polymer
        yy, xx = np.mgrid[0:R, 0:R]
        gx, gy = rng.uniform(50, 140, 2)
        a += 160 * np.exp(-(((xx - gx) / 28) ** 2 + ((yy - gy) / 14) ** 2))[..., None]
    a += rng.normal(0, 4 if cond != "toi" else 9, a.shape)
    img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    if cond == "mo":
        img = img.filter(ImageFilter.GaussianBlur(rng.uniform(1.5, 3.0)))
    return np.asarray(img.resize((config.STORE_SIZE, config.STORE_SIZE), Image.BILINEAR), dtype=np.uint8)


def make_video(cls, note_img, session, rng, cond):
    split, gain, style = SESSIONS[session]
    bg = background(style, rng, 1.0)
    a0 = rng.uniform(-180, 180)
    path = [(a0, a0 + rng.uniform(-40, 40)),                   # góc xoay đầu -> cuối video
            (s := rng.uniform(1.1, 1.9), s * rng.uniform(0.85, 1.15)),   # tỉ lệ (chiều dài tờ ~ 80–150% khung)
            (rng.uniform(70, 122), rng.uniform(70, 122)),     # tâm x
            (rng.uniform(70, 110), rng.uniform(70, 110))]     # tâm y
    if note_img is None:
        note_img = distractor(rng)
    return [render_frame(note_img, i / (FRAMES - 1), path, rng, gain, cond, bg) for i in range(FRAMES)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--videos", type=int, default=2, help="số video mỗi (tờ, buổi) ở tập train; val/test gấp 1,5")
    ap.add_argument("--bg-videos", type=int, default=8, help="số video nền mỗi buổi train")
    ap.add_argument("--seed", type=int, default=config.SEED)
    ap.add_argument("--no-png", action="store_true", help="không ghi ảnh PNG của tập test")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)

    rows = []                                                  # (ảnh, nhãn, tờ, buổi, video, khung, điều kiện, tập)
    for session, (split, _, _) in SESSIONS.items():
        n_vid = a.videos if split == "train" else max(1, int(round(a.videos * 1.5)))
        for cls in range(1, config.NUM_CLASSES):
            for note, nsplit in NOTE_SPLIT.items():
                if nsplit != split:
                    continue
                sides = [draw_note(cls, side, np.random.default_rng([a.seed, cls, int(note[1:])])) for side in (0, 1)]
                for v in range(n_vid):
                    cond = CONDS[(v + cls + int(note[1:])) % len(CONDS)]
                    video = f"{config.CLASSES[cls]}_{note}_{session}_synth_{cond}{v}"
                    for f, im in enumerate(make_video(cls, sides[v % 2], session, rng, cond)):
                        rows.append((im, cls, f"{config.CLASSES[cls]}_{note}", session, video, f, cond, split))
        n_bg = a.bg_videos if split == "train" else max(2, a.bg_videos // 2)
        for v in range(n_bg):
            cond = CONDS[v % len(CONDS)] if v % len(CONDS) in (0, 3, 5) else "phang"
            video = f"nen_x_{session}_synth_{cond}{v}"
            for f, im in enumerate(make_video(0, None, session, rng, cond)):
                rows.append((im, 0, "nen_x", session, video, f, cond, split))

    out = config.DATA_DIR / "synthetic.npz"
    out.parent.mkdir(parents=True, exist_ok=True)
    cols = list(zip(*rows))
    np.savez_compressed(out, images=np.stack(cols[0]), label=np.array(cols[1], np.int64),
                        note=np.array(cols[2]), session=np.array(cols[3]), video=np.array(cols[4]),
                        frame=np.array(cols[5], np.int64), cond=np.array(cols[6]), split=np.array(cols[7]))
    lab, spl = np.array(cols[1]), np.array(cols[7])
    for s in ("train", "val", "test"):
        print(f"  {s:5s}: {int((spl == s).sum()):5d} khung, {len(set(np.array(cols[4])[spl == s]))} video, "
              f"nền {int(((spl == s) & (lab == 0)).sum())} khung")
    if not a.no_png:
        png = config.DATA_DIR / "synthetic_png"
        png.mkdir(exist_ok=True)
        for im, _, _, _, video, f, _, split in rows:
            if split == "test":
                Image.fromarray(im).save(png / f"{video}_{f:03d}.png")
        print(f"  ảnh PNG tập test (để thử chương trình Pi): {png}")
    print(f"✓ {out}: {len(rows)} khung {config.STORE_SIZE}x{config.STORE_SIZE} màu")


if __name__ == "__main__":
    main()
