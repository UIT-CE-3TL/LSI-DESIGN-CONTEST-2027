"""Xuất tham số số nguyên, bảng mô tả tầng và vector kiểm thử cho RTL (Verilog) của bộ phân loại tờ tiền.

Chạy:  python model/luong_tu/export.py --run M8_64c [--n 20] [--split val]

Định dạng .mem: mỗi dòng một số hệ 16 (hex), dạng bù 2, đọc bằng
$readmemh trong Verilog.
    int4         -> 1 chữ số hex   (trọng số khi --wbits 4; ví dụ -3 -> "d", 7 -> "7")
    int8 / uint8 -> 2 chữ số hex   (ví dụ -3 -> "fd", 200 -> "c8")
    int32        -> 8 chữ số hex   (bias, logit, margin)

Thứ tự phần tử (rất quan trọng khi viết RTL):
    trọng số conv 3x3   W[o][c][ky][kx]      (kênh ra, kênh vào, hàng, cột của bộ lọc)
    trọng số fc         W[k][i]              (lớp, chỉ số đầu vào); i = c*S*S + h*S + w (trải phẳng kênh, hàng, cột)
                        Trong all_w.mem mỗi hàng W[k] được ĐỆM SỐ 0 cho đủ bội số của 9 (ceil(in/9)*9 phần tử) để RTL đọc
                        đúng 9 trọng số mỗi từ ROM như tầng conv (fc_engine.v). File fc_w.mem riêng thì không đệm.
    ảnh / feature map   X[c][h][w]           (kênh, hàng, cột); ảnh màu c = 0 R, 1 G, 2 B
    (Giao thức SPI gửi ảnh theo hàng, mỗi điểm R, G, B xen kẽ: spi_slave phải đổi chỗ khi ghi vào bộ đệm.)

Kết quả trong model/exports/export_<run>/:
    weights/<tầng>_w.mem, weights/<tầng>_b.mem      trọng số, bias từng tầng
    weights/all_w.mem, weights/all_b.mem            mọi tầng nối liền (một ROM trọng số cho cả lõi), mỗi dòng 1 trọng số
    weights/all_w36.mem                             ROM ĐÓNG GÓI cho money_core (20/12): mỗi dòng 36 bit (9 chữ số hex).
    weights/all_w36_b<k>.mem                        cùng ROM chia bank 1.024 dòng cho wrom36.v (21/12, mỗi bank 1 RAMB36)
                                                    Tầng int4: 1 dòng = 1 từ 9 trọng số, trọng số j ở bit 4j..4j+3.
                                                    Tầng int8: 1 từ 9 trọng số (72 bit, trọng số j ở bit 8j..8j+7) chiếm
                                                    2 dòng liền nhau: dòng chẵn = bit 35..0, dòng lẻ = bit 71..36.
                                                    36 bit = đúng độ rộng một cổng RAMB36 của Spartan-7.
    layers.mem, layers.json                         BẢNG MÔ TẢ TẦNG cho layer_ctrl (xem README.md sinh ra)
    testvec/img<i>_input.mem, _conv1 … _conv4 (sau pool), _fc (10 logit), _result (lớp, margin)
    testvec/labels.csv                              nhãn thật, lớp và margin golden của từng ảnh kiểm thử
    README.md                                       mô tả các tầng, shift, kích thước, định dạng
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import json

import numpy as np

import config
import data
import golden_int

DESC_FIELDS = ["type", "in_ch", "out_ch", "in_size", "pool", "shift", "wbits", "w_base", "b_base"]


def to_hex(arr, bits):
    mask, width = (1 << bits) - 1, max(1, bits // 4)
    return [format(int(v) & mask, f"0{width}x") for v in np.asarray(arr).ravel()]


def write_mem(path, arr, bits):
    path.write_text("\n".join(to_hex(arr, bits)) + "\n")


def rom_weights(L):
    """Trọng số của tầng như nằm trong ROM chung all_w.mem: conv giữ nguyên (mỗi bộ lọc 9 phần tử); fc / head đệm 0 mỗi
    hàng cho đủ bội số của 9 -> mỗi từ ROM 9 trọng số luôn thuộc cùng một hàng (fc_engine đọc 9 đầu vào một nhịp)."""
    w = np.asarray(L["w"])
    if L["type"] == "conv":
        return w.ravel()
    w = w.reshape(w.shape[0], -1)
    pad = (-w.shape[1]) % 9
    return np.pad(w, ((0, 0), (0, pad))).ravel()


def rom36_rows(layers):
    """Các dòng 36 bit của ROM đóng gói (xem đầu file). Trả về list số nguyên Python (không giới hạn bit)."""
    rows = []
    for L in layers:
        words = rom_weights(L).astype(np.int64).reshape(-1, 9)
        bits = int(L["wbits"])
        if bits not in (4, 8):
            raise SystemExit(f"Tầng {L['name']}: ROM đóng gói chỉ hỗ trợ int4/int8, gặp int{bits}")
        mask = (1 << bits) - 1
        for wv in words:
            v = 0
            for j, x in enumerate(wv):
                v |= (int(x) & mask) << (bits * j)
            if bits == 4:
                rows.append(v)
            else:
                rows += [v & ((1 << 36) - 1), v >> 36]
    return rows


def layer_descriptors(layers, img, in_ch):
    """Bảng mô tả tầng: layer_ctrl đọc bảng này để biết chạy tầng nào, kích thước bao nhiêu, đọc trọng số ở đâu."""
    rows, s, c_in, w_base, b_base = [], img, in_ch, 0, 0
    for L in layers:
        out_ch = L["w"].shape[0]
        rows.append({"name": L["name"], "type": {"conv": 0, "fc": 1, "head": 2}[L["type"]],
                     "in_ch": int(c_in if L["type"] == "conv" else L["w"].shape[1]),
                     "out_ch": int(out_ch), "in_size": int(s), "pool": int(bool(L.get("pool"))),
                     "shift": int(L.get("shift", 0)), "wbits": int(L["wbits"]), "w_base": w_base, "b_base": b_base})
        w_base += int(rom_weights(L).size)
        b_base += int(L["b"].size)
        if L["type"] == "conv":
            c_in, s = out_ch, s // 2 if L["pool"] else s
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--n", type=int, default=20, help="số ảnh làm vector kiểm thử")
    ap.add_argument("--rtl", action="store_true",
                    help="chép all_w36.mem, all_b.mem, layers.mem sang rtl/rom/ (ROM mà money_top và Vivado nạp)")
    ap.add_argument("--split", default="val", choices=["val", "test"], help="lấy ảnh kiểm thử từ tập nào (mặc định val để không đụng tập test trước cổng quyết định)")
    a = ap.parse_args()
    out_dir = config.export_dir_for(a.run)
    qfile = out_dir / "qparams.npz"
    meta, layers = golden_int.load_meta(qfile), golden_int.load_qparams(qfile)
    img, gray = meta["img"], meta["gray"]
    in_ch = 1 if gray else 3
    wdir, tdir = out_dir / "weights", out_dir / "testvec"
    wdir.mkdir(parents=True, exist_ok=True)
    tdir.mkdir(parents=True, exist_ok=True)

    # 1) Trọng số, bias, ROM chung và bảng mô tả tầng
    wb = max(L["wbits"] for L in layers)
    for L in layers:
        write_mem(wdir / f"{L['name']}_w.mem", L["w"], L["wbits"])
        write_mem(wdir / f"{L['name']}_b.mem", L["b"], 32)
    write_mem(wdir / "all_w.mem", np.concatenate([rom_weights(L) for L in layers]), wb)
    write_mem(wdir / "all_b.mem", np.concatenate([L["b"].ravel() for L in layers]), 32)
    r36 = rom36_rows(layers)
    (wdir / "all_w36.mem").write_text("\n".join(f"{v:09x}" for v in r36) + "\n")
    nbank = -(-len(r36) // 1024)                       # wrom36: mỗi bank 1.024 dòng = 1 RAMB36 (1K×36)
    for k in range(nbank):
        part = r36[1024 * k: 1024 * (k + 1)]
        part = part + [0] * (1024 - len(part))
        (wdir / f"all_w36_b{k}.mem").write_text("\n".join(f"{v:09x}" for v in part) + "\n")
    print(f"  ROM đóng gói all_w36.mem: {len(r36)} dòng × 36 bit = {36 * len(r36)} bit "
          f"(khoảng {-(-len(r36) // 1024)} RAMB36 ở chế độ 1024×36); all_w.mem 8 bit/trọng số: "
          f"{8 * sum(rom_weights(L).size for L in layers)} bit")
    desc = layer_descriptors(layers, img, in_ch)
    (out_dir / "layers.json").write_text(json.dumps(desc, indent=2, ensure_ascii=False), encoding="utf-8")
    write_mem(out_dir / "layers.mem", [[r[k] for k in DESC_FIELDS] for r in desc], 16)
    if a.rtl:
        import shutil
        rom = config.CLASS_ROOT / "rtl" / "rom"
        rom.mkdir(parents=True, exist_ok=True)
        files = [wdir / "all_b.mem", out_dir / "layers.mem"] + sorted(wdir.glob("all_w36_b*.mem"))
        for f in files:
            shutil.copy(f, rom / f.name)
        nb = len(list(wdir.glob("all_w36_b*.mem")))
        (rom / "MO_HINH.txt").write_text(f"{a.run}\n{len(desc)} tầng\n{nb} bank ROM trọng số\n", encoding="utf-8")
        print(f"  Đã chép ROM của {a.run} sang {rom.relative_to(config.CLASS_ROOT)}/ "
              f"(money_top: N_LAYERS = {len(desc)}, W_NBANK = {nb})")

    # 2) Vector kiểm thử: lấy đều các lớp từ tập test, không tăng cường, qua golden model
    ds = data.load_sources(meta["sources"])
    idx_all = data.split(ds)[a.split]
    rng = np.random.default_rng(config.SEED)
    picks = []
    for c in range(config.NUM_CLASSES):
        cand = idx_all[ds["label"][idx_all] == c]
        if len(cand):
            picks += list(rng.choice(cand, min(len(cand), max(1, a.n // config.NUM_CLASSES)), replace=False))
    idx = np.array(picks[:a.n])
    imgs = data.plain_batch(ds, idx, img, gray)
    logits, trace = golden_int.infer(imgs, layers, gray, keep=True)
    cls, margin = golden_int.top2(logits)
    csv = ["img,dataset_index,video,label,label_vi,golden_class,golden_margin"]
    for i in range(len(idx)):
        for name, t in trace:
            write_mem(tdir / f"img{i:02d}_{name}.mem", t[i], 32 if name == "fc" else 8)
        write_mem(tdir / f"img{i:02d}_result.mem", [cls[i], margin[i]], 32)
        lab = int(ds["label"][idx[i]])
        csv.append(f"{i},{idx[i]},{ds['video'][idx[i]]},{lab},{config.CLASS_VI[lab]},{cls[i]},{margin[i]}")
    (tdir / "labels.csv").write_text("\n".join(csv) + "\n", encoding="utf-8")

    # 3) README mô tả
    shapes = {name: list(t.shape[1:]) for name, t in trace}
    lines = [f"# Tham số số nguyên cho RTL – {a.run}", "",
             "> Sinh tự động bởi `model/luong_tu/quantize.py` và `model/luong_tu/export.py` – không sửa tay.", "",
             f"- Cách lượng tử hóa: {meta.get('how', '')}; nguồn dữ liệu: {', '.join(meta['sources'])}.",
             f"- Ảnh vào: {img}×{img} {'xám' if gray else 'màu'}, uint8, f = 8 ({meta['input']}).",
             f"- Đầu ra: 10 logit int32 (f = {meta['f_logit']}); lớp = argmax (bằng điểm lấy chỉ số nhỏ hơn), "
             "margin = logit lớn nhất − logit lớn nhì.",
             f"- Lớp 0..9: {', '.join(config.CLASS_VI)} (lớp 0 = nền, thiết bị im lặng).", "",
             "| Tầng | Loại | Trọng số | Kích thước trọng số | f_in | fw | f_out | shift | Pool | Đầu ra |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for L in layers:
        lines.append(f"| {L['name']} | {'conv 3×3 + ReLU' if L['type'] == 'conv' else 'Linear (logit)'} | "
                     f"int{L['wbits']} | {list(L['w'].shape)} | {L['f_in']} | {L['fw']} | {L.get('f_out', '–')} | "
                     f"{L.get('shift', '–')} | {'có' if L.get('pool') else 'không'} | {shapes[L['name']]} |")
    lines += ["", "Công thức tầng conv: `y = clamp((acc + 2^(shift-1)) >> shift, 0, 255)`, rồi MaxPool 2×2. "
              "Tầng fc: `logit = Σ W·x + b` (int32), x trải phẳng theo (kênh, hàng, cột).", "",
              "## Bảng mô tả tầng (`layers.mem`, `layers.json`)", "",
              "Mỗi tầng 9 dòng 16 bit trong `layers.mem`, theo thứ tự: " + ", ".join(f"`{f}`" for f in DESC_FIELDS) +
              ". `type` 0 = conv 3×3 + ReLU (+ pool), 1 = Linear, 2 = conv 1×1 từng ô (bộ tìm tờ). `w_base`, `b_base` là địa chỉ (đếm theo phần tử) "
              "trong `weights/all_w.mem`, `weights/all_b.mem`. Trong `all_w.mem`, mỗi hàng trọng số của fc (và head) được đệm số 0 cho đủ "
              "bội số của 9 phần tử (từ ROM 9 trọng số không vắt qua hai hàng); `w_base` luôn chia hết cho 9.", "",
              "| " + " | ".join(["tầng"] + DESC_FIELDS) + " |", "|" + "---|" * (len(DESC_FIELDS) + 1)]
    lines += ["| " + " | ".join([r["name"]] + [str(r[k]) for k in DESC_FIELDS]) + " |" for r in desc]
    lines += ["", f"Vector kiểm thử: {len(idx)} ảnh tập {a.split} (chia đều các lớp) trong `testvec/`; "
              "`imgXX_result.mem` = 2 dòng 32 bit (lớp, margin); `labels.csv` ghi nhãn thật và kết quả golden."]
    (out_dir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    n_w = sum(L["w"].size for L in layers)
    print(f"✓ Đã xuất {len(layers)} tầng ({n_w:,} trọng số, ROM {wb} bit), bảng mô tả tầng và {len(idx)} ảnh kiểm thử "
          f"vào {out_dir.relative_to(config.CLASS_ROOT).as_posix()}/")


if __name__ == "__main__":
    main()
