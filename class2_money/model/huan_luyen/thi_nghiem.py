"""So sánh nhiều kiến trúc (giống vòng chọn B3c của Class 1): huấn luyện từng biến thể, chấm, ghi bảng so sánh.

Chạy (trong class2_money/):
    python model/huan_luyen/thi_nghiem.py --list                                  # liệt kê các biến thể
    python model/huan_luyen/thi_nghiem.py --round sang_loc --epochs 15            # vòng 1: sàng lọc 12 biến thể, epoch ngắn
    python model/huan_luyen/thi_nghiem.py --only M8_64c,D8_64c --epochs 40        # vòng 2: vài biến thể, đủ epoch
    python model/huan_luyen/thi_nghiem.py --round sang_loc --skip-train           # chỉ chấm lại các checkpoint đã có
    python model/huan_luyen/thi_nghiem.py --only M12_64c,M16_64c --name sang_loc_b --epochs 15   # một phần vòng 1 trên máy khác
    python model/huan_luyen/thi_nghiem.py --gop sang_loc_a,sang_loc_b --name sang_loc            # gộp các vòng (bảng + hình chung)
    python model/huan_luyen/thi_nghiem.py --round sang_loc_d2 --epochs 20                        # 12 biến thể trên dữ liệu D2 (tên <biến thể>_d2)
    python model/huan_luyen/thi_nghiem.py --doi-chieu sang_loc,sang_loc_d2                       # bảng đối chiếu D1 -> D2 từng biến thể

Phiên bản dữ liệu (config.DATA_VERSIONS): D1 = 4 bộ công khai GitHub; D2 = D1 + BlindTrix (lọc ảnh trùng test). Mọi bảng có
cột "Dữ liệu"; chỉ so các mạng với nhau trong CÙNG một phiên bản dữ liệu.
    nohup python -u model/huan_luyen/thi_nghiem.py --round sang_loc --epochs 15 > ~/money_tn.log 2>&1 &     # chạy nền

Mỗi biến thể: gọi train.py như gõ tay (tên lượt = <biến thể>[_<tag>]), rồi chấm mô hình FLOAT:
  - val:  độ chính xác từng khung, và bỏ phiếu trên các chuỗi khung webcam thật (tỉ lệ đọc sai / đọc được);
  - test: độ chính xác từng khung trên nguồn chưa từng thấy (với dữ liệu công khai: cả bộ hoang1910), và độ an toàn
          một lần nhìn: trong các khung "chắc" (lớp ≠ nền, margin ≥ T) có bao nhiêu khung sai (rủi ro), và bao nhiêu
          khung có tiền được coi là chắc (độ phủ).
  - phần cứng: tham số, MAC, KB trọng số int8, bản đồ đặc trưng lớn nhất, thời gian tính @20 MHz với 32 làn MAC.
Kết quả: mục "So sánh kiến trúc – <vòng>" trong results.md, file docs/ket_qua/so_sanh_kien_truc.md (tự sinh, không sửa tay)
và hình figures/so_do/so_sanh_kien_truc.png.

Luật chọn (docs/thiet_ke/model_spec.md mục 2, documentation/12): ưu tiên (1) độ an toàn và độ chính xác trên test khác nguồn,
(2) tỉ lệ đọc sai sau bỏ phiếu trên val, (3) ít MAC / ít trọng số. Mạng to hơn chỉ đáng dùng khi tốt hơn rõ.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))   # thư mục model/ (xem model/duong_dan.py)
import duong_dan  # noqa: E402,F401

import argparse
import datetime
import subprocess
import sys
import time

import numpy as np

import config
import data
import evaluate
import net
import report

T_REF = config.MARGIN_T     # ngưỡng "chắc" dùng chung cho mọi biến thể khi so sánh (chưa chọn riêng từng mạng)


def variant(arch, img, gray=False):
    return config.run_name(arch, img, gray), ["--arch", arch, "--img", str(img)] + (["--gray"] if gray else [])


VARIANTS = dict([                                # xếp từ rẻ đến đắt: dừng giữa chừng vẫn có các mạng nhỏ
    variant("T4", 64), variant("M8", 32), variant("M8", 48), variant("D8", 48), variant("M8", 64),
    variant("M8", 64, gray=True), variant("D8", 64), variant("P5", 64), variant("B3c", 32), variant("E8", 64),
    variant("M12", 64), variant("M16", 64),
])
ROUNDS = {"sang_loc": list(VARIANTS),
          "sang_loc_a": ["T4_64c", "M8_32c", "M8_48c", "D8_48c", "M8_64c", "M8_64g", "D8_64c", "P5_64c"],   # máy Claude
          "sang_loc_b": ["B3c_32c", "E8_64c", "M12_64c", "M16_64c"]}                                        # laptop nhóm
ROUNDS["sang_loc_d2"] = list(VARIANTS)                 # 13/12: cả 12 biến thể chạy lại trên dữ liệu D2 (tên lượt <biến thể>_d2)
# Nguồn dữ liệu cố định của từng vòng (config.DATA_VERSIONS): máy nào chạy cũng giống nhau, kể cả khi data/ có thêm nguồn mới.
ROUND_DATA = {"sang_loc": "D1", "sang_loc_a": "D1", "sang_loc_b": "D1", "sang_loc_d2": "D2"}
ROUND_TAG = {"sang_loc_d2": "d2"}
ROLE = {                                         # một dòng giải thích mỗi biến thể để làm gì
    "T4_64c": "nhỏ nhất: mạng tí hon còn đủ không?",
    "M8_32c": "M8 với ảnh 32×32 (rẻ nhất về SPI và MAC)",
    "M8_48c": "M8 với ảnh 48×48",
    "M8_64c": "đề xuất ban đầu (mốc so sánh)",
    "M8_64g": "M8 ảnh xám: màu có cần không?",
    "M12_64c": "rộng 1,5 lần",
    "M16_64c": "rộng 2 lần",
    "D8_48c": "D8 với ảnh 48×48",
    "D8_64c": "M8 + conv 64 ở 4×4 (ý tưởng B3c)",
    "E8_64c": "cặp conv ở 8×8 (ý tưởng E2_lite)",
    "P5_64c": "5 lần pool, Linear nhỏ",
    "B3c_32c": "đúng kiến trúc B3c của Class 1 (dùng lại RTL)",
}


def parse_run(r):
    arch, rest = r.split("_", 1)
    size = rest.split("_")[0]
    return arch, int(size[:-1]), size[-1] == "g"


def single_frame_safety(res, T):
    """Rủi ro và độ phủ của MỘT lần nhìn ở ngưỡng T (chưa bỏ phiếu)."""
    y, c, m = res["y"], res["cls"], res["margin"]
    sure = (c > 0) & (m >= T)
    money = y > 0
    risk = float((sure & (c != y)).sum() / max(sure.sum(), 1))
    cover = float((sure & money & (c == y)).sum() / max(money.sum(), 1))
    bg_false = float((sure & ~money).sum() / max((~money).sum(), 1))
    return risk, cover, bg_false


def score_run(r):
    model, ck = evaluate.load_model(r)
    ds = data.load_sources(ck["sources"])
    parts = data.split(ds)
    pred = evaluate.float_predictor(model, ck["img"], ck["gray"])
    res_v = evaluate.evaluate_frames(ds, parts["val"], pred)
    vote = evaluate.simulate_videos(ds, res_v, T_REF, config.VOTE_K, config.VOTE_N)
    out = {"run": r, "arch": ck["arch"], "img": ck["img"], "gray": ck["gray"], "acc_val": res_v["acc"],
           "doc_sai": vote["doc_sai"], "doc_duoc": vote["doc_duoc"], "nham_nen": vote["nham_nen"],
           "epoch": ck.get("epoch"), "sources": ck["sources"]}
    if len(parts["test"]):
        res_t = evaluate.evaluate_frames(ds, parts["test"], pred)
        out["acc_test"] = res_t["acc"]
        out["risk"], out["cover"], out["bg_false"] = single_frame_safety(res_t, T_REF)
        out["per_class_test"] = res_t["per_class"]
    a, img, g = ck["arch"], ck["img"], ck["gray"]
    out.update(params=net.deploy_params(a, img, g), macs=net.total_macs(a, img, g), act=net.max_act_bytes(a, img, g),
               spec=net.spec_text(a), du_lieu=config.data_version(ck["sources"]))
    return out


def fmt_pct(v):
    return "–" if v is None or (isinstance(v, float) and np.isnan(v)) else f"{100 * v:.1f}"


def table(rows):
    head = ("| Biến thể | Dữ liệu | Tầng | Vai trò | Đúng val % | Đúng **test** % (nguồn khác) | Rủi ro 1 lần nhìn % (test) | "
            "Độ phủ % (test) | Đọc sai sau bỏ phiếu % (val) | Đọc được % (val) | Tham số | Triệu MAC | KB int8 | "
            "ms @20 MHz, 32 làn | Phút train |")
    lines = [head, "|" + "---|" * 15]
    for o in rows:
        lines.append(
            f"| `{o['run']}` | {o.get('du_lieu', '?')} | {o['spec']} | {ROLE.get(o.get('base', o['run']), '')} | {fmt_pct(o['acc_val'])} | "
            f"**{fmt_pct(o.get('acc_test'))}** | {fmt_pct(o.get('risk'))} | {fmt_pct(o.get('cover'))} | "
            f"{fmt_pct(o['doc_sai'])} | {fmt_pct(o['doc_duoc'])} | {o['params']:,} | {o['macs'] / 1e6:.2f} | "
            f"{o['params'] / 1000:.1f} | {o['macs'] / 32 / 20e6 * 1e3:.1f} | {o.get('minutes', '–')} |")
    return "\n".join(lines)


def per_class_table(rows):
    lines = ["| Biến thể | " + " | ".join(config.CLASS_VI) + " |", "|" + "---|" * (config.NUM_CLASSES + 1)]
    for o in rows:
        if "per_class_test" in o:
            lines.append(f"| `{o['run']}` | " + " | ".join(fmt_pct(v) for v in o["per_class_test"]) + " |")
    return "\n".join(lines)


def plot(rows, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    for o in rows:
        if "acc_test" not in o:
            continue
        ax.scatter(o["macs"] / 1e6, 100 * o["acc_test"], s=20 + o["params"] / 1500, color="#2a6fb0", alpha=0.75)
        ax.annotate(o["run"], (o["macs"] / 1e6, 100 * o["acc_test"]), fontsize=7, xytext=(4, 3),
                    textcoords="offset points")
    ax.set_xlabel("triệu MAC mỗi lần nhìn (ít hơn = nhanh hơn, mạch nhỏ hơn)")
    ax.set_ylabel("đúng trên test khác nguồn (%)")
    ax.set_title("So sánh kiến trúc (kích thước chấm ~ số tham số)", fontsize=10)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def save_rows(rows, round_name, epochs):
    """Lưu số liệu một vòng ra model/ket_qua/so_sanh_<vòng>.json để gộp nhiều vòng về sau (--gop)."""
    import json
    keep = ("run", "base", "du_lieu", "arch", "img", "gray", "spec", "acc_val", "acc_test", "risk", "cover", "bg_false", "doc_sai",
            "doc_duoc", "nham_nen", "params", "macs", "act", "minutes", "per_class_test", "sources")
    out = [{k: (list(map(float, o[k])) if k == "per_class_test" else o[k]) for k in keep if k in o} for o in rows]
    path = config.KQ_DIR / f"so_sanh_{round_name}.json"
    path.write_text(json.dumps({"round": round_name, "epochs": epochs, "rows": out}, ensure_ascii=False, indent=1,
                               default=float), encoding="utf-8")


def load_rows(round_name):
    import json
    d = json.loads((config.KQ_DIR / f"so_sanh_{round_name}.json").read_text(encoding="utf-8"))
    return d["rows"], d["epochs"]


def write_doc(rows, round_name, epochs, cmd=None):
    save_rows(rows, round_name, epochs)
    rows = sorted(rows, key=lambda o: -(o.get("acc_test") or 0))
    fig = config.FIG_DIR / "so_sanh_kien_truc.png"
    plot(rows, fig)
    src = ", ".join(rows[0]["sources"]) if rows else ""
    cmd = cmd or f"python model/huan_luyen/thi_nghiem.py --round {round_name}"
    body = (f"> Ghi bởi `{cmd}` ({epochs} epoch mỗi biến thể) lúc "
            f"{datetime.datetime.now():%Y-%m-%d %H:%M}. Mô hình float; nguồn {src}. Ngưỡng \"chắc\" T = {T_REF} "
            f"(margin logit), bỏ phiếu K/N = {config.VOTE_K}/{config.VOTE_N}. Xếp theo độ chính xác test.\n\n"
            + table(rows) + "\n\nĐộ chính xác từng lớp trên test (%):\n\n" + per_class_table(rows))
    report.update_section(f"So sánh kiến trúc – {round_name}", body)
    doc = config.DOC_KQ / "so_sanh_kien_truc.md"
    old = doc.read_text(encoding="utf-8") if doc.exists() else ""
    head = ("# So sánh kiến trúc – bộ phân loại tờ tiền\n\n"
            "> File này **tự sinh** bởi `python model/huan_luyen/thi_nghiem.py` – không sửa tay. Giải thích cách đọc và lý do "
            "chọn: [`../../documentation/12_SO_SANH_KIEN_TRUC.md`](../../documentation/12_SO_SANH_KIEN_TRUC.md).\n")
    sections = {}
    if old:                                           # giữ các vòng khác đã có trong file
        for part in old.split("\n## ")[1:]:
            title, _, rest = part.partition("\n")
            sections[title.strip()] = rest.strip()
    sections[f"Vòng {round_name}"] = (body + f"\n\n![So sánh]({'../../figures/so_do/' + fig.name})")
    text = head + "".join(f"\n## {t}\n\n{b}\n" for t, b in sections.items())
    doc.write_text(text, encoding="utf-8")
    print(f"✓ Đã ghi {doc.relative_to(config.CLASS_ROOT)} và mục trong results.md")


def doi_chieu(r1, r2):
    """Bảng: mỗi biến thể một dòng, cột là kết quả ở vòng r1 và r2 (thường là cùng biến thể trên 2 phiên bản dữ liệu)."""
    rows1, _ = load_rows(r1)
    rows2, ep = load_rows(r2)
    d1 = {o.get("base", o["run"]): o for o in rows1}
    d2 = {o.get("base", o["run"]): o for o in rows2}
    v1 = next(iter(d1.values())).get("du_lieu", r1)
    v2 = next(iter(d2.values())).get("du_lieu", r2)
    pct = fmt_pct
    keys = sorted(set(d1) & set(d2), key=lambda k: -(d2[k].get("acc_test") or 0))
    lines = [f"| Biến thể | Triệu MAC | Đúng test % ({v1}) | Đúng test % ({v2}) | Thay đổi (điểm) | Rủi ro % ({v1}) | Rủi ro % ({v2}) | "
             f"Đúng val % ({v1}) | Đúng val % ({v2}) | Hạng ({v1} → {v2}) |", "|" + "---|" * 10]
    rank1 = {k: i + 1 for i, k in enumerate(sorted(d1, key=lambda k: -(d1[k].get("acc_test") or 0)))}
    rank2 = {k: i + 1 for i, k in enumerate(keys)}
    for k in keys:
        a, b = d1[k], d2[k]
        lines.append(f"| `{k}` | {b['macs'] / 1e6:.2f} | {pct(a.get('acc_test'))} | **{pct(b.get('acc_test'))}** | "
                     f"{100 * (b.get('acc_test', 0) - a.get('acc_test', 0)):+.1f} | {pct(a.get('risk'))} | {pct(b.get('risk'))} | "
                     f"{pct(a['acc_val'])} | {pct(b['acc_val'])} | {rank1.get(k, '–')} → {rank2[k]} |")
    desc = "; ".join(f"**{k}** = {config.DATA_VERSIONS[k]['mo_ta']}" for k in (v1, v2) if k in config.DATA_VERSIONS)
    body = (f"> Ghi bởi `python model/huan_luyen/thi_nghiem.py --doi-chieu {r1},{r2}`. Cùng biến thể, cùng số epoch, cùng seed, cùng tăng cường; "
            f"chỉ khác dữ liệu. {desc}. Val khác nhau giữa 2 phiên bản (D2 có thêm val của BlindTrix) nên so val chỉ để tham khảo; "
            f"test giống hệt nhau (hoang1910) nên **cột test so trực tiếp được**.\n\n" + "\n".join(lines))
    title = f"Đối chiếu dữ liệu {v1} → {v2}"
    report.update_section(title, body)
    doc = config.DOC_KQ / "so_sanh_kien_truc.md"
    text = doc.read_text(encoding="utf-8")
    head, *secs = text.split("\n## ")
    d = {x.split("\n", 1)[0].strip(): x.split("\n", 1)[1] for x in secs}
    d = {title: "\n" + body + "\n", **{k: v for k, v in d.items() if k != title}}
    doc.write_text(head + "".join(f"\n## {k}\n{v}" for k, v in d.items()), encoding="utf-8")
    print("\n".join(lines))
    print(f"✓ Đã ghi mục \"{title}\" vào docs/ket_qua/so_sanh_kien_truc.md và results.md")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", default=None, choices=list(ROUNDS), help="một vòng định sẵn")
    ap.add_argument("--only", default=None, help="danh sách biến thể, cách nhau dấu phẩy")
    ap.add_argument("--name", default=None, help="tên vòng khi dùng --only (mặc định: chon_loc)")
    ap.add_argument("--sources", default=None)
    ap.add_argument("--epochs", type=int, default=None)
    ap.add_argument("--tag", default="", help="hậu tố tên lượt (ví dụ s2 khi chạy lại với seed khác)")
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--skip-train", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--gop", default=None, help="gộp các vòng đã chạy (ví dụ sang_loc_a,sang_loc_b) thành vòng --name")
    ap.add_argument("--doi-chieu", default=None, help="đối chiếu 2 vòng, ví dụ sang_loc,sang_loc_d2 (cùng biến thể, khác dữ liệu)")
    a = ap.parse_args()
    if a.doi_chieu:                                   # không train: đối chiếu cùng biến thể giữa 2 vòng (2 phiên bản dữ liệu)
        doi_chieu(*a.doi_chieu.split(","))
        return
    if a.gop:                                         # không train: ghép bảng và hình của nhiều vòng
        rows, ep = [], None
        for r in a.gop.split(","):
            rr, ep = load_rows(r)
            rows += rr
        name = a.name or "sang_loc"
        write_doc(rows, name, ep, cmd=f"python model/huan_luyen/thi_nghiem.py --gop {a.gop} --name {name}")
        print(table(sorted(rows, key=lambda o: -(o.get("acc_test") or 0))))
        return
    if a.list:
        for r, args in VARIANTS.items():
            arch, img, g = parse_run(r)
            print(f"{r:10s} {net.spec_text(arch):24s} {net.total_macs(arch, img, g) / 1e6:6.2f} triệu MAC  {ROLE.get(r, '')}")
        return
    runs = a.only.split(",") if a.only else ROUNDS[a.round or "sang_loc"]
    round_name = a.name or a.round or ("chon_loc" if a.only else "sang_loc")
    if a.sources is None and round_name in ROUND_DATA:
        a.sources = ",".join(config.DATA_VERSIONS[ROUND_DATA[round_name]]["sources"])
    if not a.tag and round_name in ROUND_TAG:
        a.tag = ROUND_TAG[round_name]
    rows = []
    for r in runs:
        if r not in VARIANTS:
            raise SystemExit(f"Không biết biến thể {r}; xem --list")
        run = r + (f"_{a.tag}" if a.tag else "")
        minutes = None
        if not a.skip_train:
            cmd = [sys.executable, "-u", str(config.MODEL_DIR / "huan_luyen" / "train.py"), *VARIANTS[r]]
            cmd += ["--sources", a.sources] if a.sources else []
            cmd += ["--epochs", str(a.epochs)] if a.epochs else []
            cmd += ["--tag", a.tag] if a.tag else []
            cmd += ["--seed", str(a.seed)] if a.seed is not None else []
            print(">>", " ".join(cmd[1:]), flush=True)
            t0 = time.time()
            subprocess.run(cmd, check=True)
            minutes = round((time.time() - t0) / 60, 1)
        o = score_run(run)
        o["minutes"] = minutes
        o["run"], o["base"] = run, r
        rows.append(o)
        print(f"   {run}: đúng val {o['acc_val']:.3f}, đúng test {o.get('acc_test', float('nan')):.3f}, "
              f"rủi ro {o.get('risk', float('nan')):.3f}, đọc sai (val) {o['doc_sai']:.3f}", flush=True)
        write_doc(rows, round_name, a.epochs or config.EPOCHS)   # ghi sau mỗi biến thể: dừng giữa chừng vẫn có bảng
    print(table(sorted(rows, key=lambda o: -(o.get("acc_test") or 0))))


if __name__ == "__main__":
    main()
