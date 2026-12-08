"""Xuất tham số số nguyên và vector kiểm thử cho RTL (Verilog) của mạng đếm xe.

Chạy:  python model/export.py --run F8_96g [--n 20]

Định dạng .mem: mỗi dòng một số hệ 16 (hex), dạng bù 2, đọc bằng $readmemh trong Verilog.
    int8 / uint8 -> 2 chữ số hex   (ví dụ -3 -> "fd", 200 -> "c8")
    int16        -> 4 chữ số hex   (conv1 nếu lượng tử hóa int16)
    int32        -> 8 chữ số hex   (bias, logit của head)

Thứ tự phần tử (rất quan trọng khi viết RTL):
    trọng số conv 3x3   W[o][c][ky][kx]   (kênh ra, kênh vào, hàng, cột của bộ lọc)
    trọng số head 1x1   W[k][c]           (lớp, kênh vào)
    ảnh / feature map   X[c][h][w]        (kênh, hàng, cột); ảnh xám chỉ có c = 0
    lưới mã lớp         M[h][w]           (hàng, cột của lưới), mỗi ô 1 byte 0..4

Kết quả trong model/export_<run>/:
    weights/<tầng>_w.mem, weights/<tầng>_b.mem
    testvec/img<i>_input.mem, img<i>_conv1.mem … img<i>_conv4.mem, img<i>_head.mem, img<i>_classmap.mem
    testvec/labels.csv     số xe thật và số xe golden đếm được của từng ảnh kiểm thử
    README.md              mô tả các tầng, shift, kích thước, định dạng
"""

import argparse

import numpy as np

import config
import data
import golden_int
import labels
import postprocess


def to_hex(arr, bits):
    mask, width = (1 << bits) - 1, bits // 4
    return [format(int(v) & mask, f"0{width}x") for v in np.asarray(arr).ravel()]


def write_mem(path, arr, bits):
    path.write_text("\n".join(to_hex(arr, bits)) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--n", type=int, default=20, help="số ảnh test làm vector kiểm thử")
    a = ap.parse_args()
    out_dir = config.export_dir_for(a.run)
    qfile = out_dir / "qparams.npz"
    meta, layers = golden_int.load_meta(qfile), golden_int.load_qparams(qfile)
    size, gray = meta["img"], meta["gray"]
    wdir, tdir = out_dir / "weights", out_dir / "testvec"
    wdir.mkdir(parents=True, exist_ok=True)
    tdir.mkdir(parents=True, exist_ok=True)

    # 1) Trọng số và bias
    for L in layers:
        write_mem(wdir / f"{L['name']}_w.mem", L["w"], L["wbits"])
        write_mem(wdir / f"{L['name']}_b.mem", L["b"], 32)

    # 2) Vector kiểm thử: ảnh test (không tăng cường) qua golden model, giữ đầu ra từng tầng
    ds = data.load_sources(meta["sources"])
    idx = data.split(ds)["test"][:a.n]
    items = [data.plain(ds["images"][j], ds["objs"][j], size) for j in idx]
    imgs = np.stack([im for im, _ in items])
    logits, trace = golden_int.infer(imgs, layers, gray, keep=True)
    maps = np.argmax(logits, axis=1)
    csv = ["img,dataset_index,gt_car,gt_motorbike,gt_bus,gt_truck,pred_car,pred_motorbike,pred_bus,pred_truck"]
    for i in range(len(idx)):
        for name, t in trace:
            bits = 8 if name in ("input",) or name.startswith("conv") else 32
            write_mem(tdir / f"img{i:02d}_{name}.mem", t[i], bits)
        write_mem(tdir / f"img{i:02d}_classmap.mem", maps[i], 8)
        big, _ = labels.split_objects(items[i][1])                 # chỉ đếm xe đủ lớn (như khi đánh giá)
        gt = np.bincount(big[:, 4].astype(int), minlength=config.NUM_CLASSES)[1:]
        pc = postprocess.count(postprocess.detect(maps[i]), config.NUM_CLASSES)[1:]
        csv.append(f"{i},{idx[i]}," + ",".join(map(str, [*gt, *pc])))
    (tdir / "labels.csv").write_text("\n".join(csv) + "\n")

    # 3) README mô tả
    shapes = {name: list(t.shape[1:]) for name, t in trace}
    g = size // config.STRIDE
    lines = [f"# Tham số số nguyên cho RTL – {a.run}", "",
             "> Sinh tự động bởi `model/quantize.py` và `model/export.py` – không sửa tay.", "",
             f"- Ảnh vào: {size}×{size} {'xám' if gray else 'RGB'}, uint8, f = 8 ({meta['input']}).",
             f"- Lưới ra: {g}×{g} ô, mỗi ô 8×8 điểm ảnh; mã lớp 0..4 = {', '.join(config.CLASSES)}.",
             "- Mã lớp = argmax của 5 logit int32; bằng điểm thì lấy chỉ số nhỏ hơn.", "",
             "| Tầng | Loại | Trọng số | Kích thước trọng số | f_in | fw | f_out | shift | Pool | Đầu ra |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for L in layers:
        lines.append(f"| {L['name']} | {'conv 3×3 + ReLU' if L['type'] == 'conv' else 'conv 1×1 (logit)'} | "
                     f"int{L['wbits']} | {L['w_shape']} | {L['f_in']} | {L['fw']} | {L.get('f_out', '–')} | "
                     f"{L.get('shift', '–')} | {'có' if L.get('pool') else 'không'} | {shapes[L['name']]} |")
    lines += ["", "Công thức mỗi tầng conv: `y = clamp((acc + 2^(shift-1)) >> shift, 0, 255)`, rồi MaxPool 2×2 "
              "nếu cột Pool là \"có\". Head: `logit = Σ W·x + b` (int32).", "",
              f"Vector kiểm thử: {len(idx)} ảnh test trong `testvec/`; `labels.csv` ghi số xe thật và số xe "
              "golden đếm được (mỗi ô sáng là một xe, như mặc định của postprocess.py)."]
    (out_dir / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    n_w = sum(L["w"].size for L in layers)
    print(f"✓ Đã xuất {len(layers)} tầng ({n_w:,} trọng số) và {len(idx)} ảnh kiểm thử vào "
          f"{out_dir.relative_to(config.CLASS_ROOT).as_posix()}/")


if __name__ == "__main__":
    main()
