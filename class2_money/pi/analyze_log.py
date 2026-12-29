"""Gộp log money_reader: mỗi CSV là một lần giơ một tờ, hoặc một lần thử nền."""
import argparse
import csv
from collections import Counter
from pathlib import Path
from statistics import mean


def trial(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or not {"backend", "label_vnd", "spoken_vnd", "elapsed_ms"} <= rows[0].keys():
        raise ValueError(f"{path}: cần log mới có dữ liệu và --label")
    meta = {(r["backend"], r["label_vnd"]) for r in rows}
    if len(meta) != 1 or not rows[0]["label_vnd"]:
        raise ValueError(f"{path}: cần đúng một nhãn cho mỗi CSV")
    backend, label = meta.pop()
    label = int(label)
    spoken = [int(r["spoken_vnd"]) for r in rows if r["spoken_vnd"]]
    failed = any(r["audio_status"] == "error" for r in rows)
    # Đọc sai ít nhất một lần thì tính sai, kể cả sau đó đọc lại đúng.
    if not label:
        result = "false_alarm" if spoken else "background"
    elif spoken:
        result = "wrong" if any(d != label for d in spoken) else "correct"
    else:
        result = "unsure" if any(r["su_kien"] == "chua ro" for r in rows) else "silent"
    times = [float(r["infer_ms"]) for r in rows if r["infer_ms"]]
    elapsed = float(rows[-1]["elapsed_ms"])
    return dict(file=path.name, backend=backend, label_vnd=label, result=result,
                spoken_vnd=" ".join(map(str, spoken)), audio_error=int(failed),
                played=sum(r["audio_status"] == "played" for r in rows),
                first_decision_ms=next((r["decision_ms"] for r in rows if r["spoken_vnd"]), ""),
                infer_ms=mean(times) if times else "", calls=len(times),
                calls_per_s=1000*len(times)/elapsed if elapsed > 0 else "")


def summarize(trials):
    lines = ["# Kết quả theo lần giơ tờ", "",
             "Chấm quyết định phần mềm. Xem thêm audio_error và played trong CSV để kiểm tra đầu ra loa.",
             "", "| Backend | Có tiền | Đúng | Sai | Chưa rõ | Im lặng | Đọc nhầm trên nền |",
             "|---|---:|---:|---:|---:|---:|---:|"]
    for backend in sorted({t["backend"] for t in trials}):
        counts = Counter(t["result"] for t in trials if t["backend"] == backend)
        n = sum(counts[k] for k in ("correct", "wrong", "unsure", "silent"))
        bg = counts["background"] + counts["false_alarm"]
        cells = [f"{counts[k]} ({counts[k]/n:.1%})" if n else "—"
                 for k in ("correct", "wrong", "unsure", "silent")]
        alarm = f"{counts['false_alarm']}/{bg}" if bg else "—"
        lines.append(f"| {backend} | {n} | " + " | ".join(cells) + f" | {alarm} |")
    lines += ["", "Một quyết định sai khiến cả lượt bị tính sai. Mẫu nền có mẫu số riêng.",
              "Backend fake chỉ dùng thử chương trình. Đối chiếu âm thanh thực tế trước khi báo cáo."]
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("folder", type=Path, help="Thư mục chỉ chứa CSV từ money_reader")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    trials = [trial(p) for p in sorted(a.folder.glob("*.csv"))]
    if not trials:
        ap.error("Không tìm thấy CSV")
    a.out.mkdir(parents=True, exist_ok=False)
    with (a.out / "trials.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(trials[0]))
        writer.writeheader()
        writer.writerows(trials)
    md = summarize(trials)
    (a.out / "safety.md").write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
