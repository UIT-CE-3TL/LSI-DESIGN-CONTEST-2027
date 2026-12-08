"""Hậu xử lý: từ lưới mã lớp (FPGA hoặc mô hình trả về) ra danh sách xe và số xe theo lớp.

Dùng chung cho đánh giá trên máy tính và chương trình trên Raspberry Pi, nên chỉ dùng NumPy.

Mỗi ô có một mã lớp (0 nền, 1..4 loại xe), là argmax của 5 điểm ở ô đó. Có hai cách đổi lưới ra xe:
  - Mặc định (merge=False): mỗi ô sáng là một xe, vị trí = tâm ô. Mạng được huấn luyện để chỉ sáng ở ô
    chứa TÂM xe, nên đây là cách đọc khớp với nhãn.
  - merge=True: các ô CÙNG LỚP nằm kề nhau (8 hướng) gộp thành một cụm = một xe, vị trí = trọng tâm cụm.
    Sửa được lỗi xe to sáng 2–3 ô, nhưng gộp nhầm các xe đứng sát nhau thành một.
Thử trên dữ liệu thật (COCO val + VisDrone val, 08/12/2026): bỏ gộp tăng F1 test từ 0,362 lên 0,398 (Recall
0,33 -> 0,56), vì ở cảnh đông xe các xe sát nhau bị gộp rất nhiều. Vì vậy mặc định là không gộp; nên thử lại
với dữ liệu camera giao thông giống cảnh demo bằng --merge.
"""

import numpy as np

NEIGHBORS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def components(class_map):
    """class_map: (G, G) số nguyên. Trả về list (lớp, trọng tâm hàng, trọng tâm cột, số ô) cho từng cụm."""
    g_h, g_w = class_map.shape
    seen = np.zeros(class_map.shape, dtype=bool)
    out = []
    for r in range(g_h):
        for c in range(g_w):
            k = int(class_map[r, c])
            if k <= 0 or seen[r, c]:
                continue
            stack, cells = [(r, c)], []
            seen[r, c] = True
            while stack:                                    # tìm theo chiều sâu, không đệ quy
                y, x = stack.pop()
                cells.append((y, x))
                for dy, dx in NEIGHBORS:
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < g_h and 0 <= nx < g_w and not seen[ny, nx] and class_map[ny, nx] == k:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            ys, xs = zip(*cells)
            out.append((k, float(np.mean(ys)) + 0.5, float(np.mean(xs)) + 0.5, len(cells)))
    return out


def detect(class_map, merge=False):
    """Lưới mã lớp -> mảng (n, 3) [lớp, cx, cy] với cx, cy tính bằng ô (tâm ô (i, j) là (j+0.5, i+0.5)).
    merge=False (mặc định): mỗi ô sáng là một xe. merge=True: gộp các ô cùng lớp kề nhau thành một xe."""
    if merge:
        dets = [(k, cx, cy) for k, cy, cx, _ in components(class_map)]
    else:
        ys, xs = np.nonzero(class_map > 0)
        dets = [(int(class_map[y, x]), x + 0.5, y + 0.5) for y, x in zip(ys, xs)]
    return np.array(dets, dtype=np.float32).reshape(-1, 3)


def count(dets, num_classes=5):
    """Số xe mỗi lớp: mảng độ dài num_classes (phần tử 0 luôn bằng 0)."""
    return np.bincount(dets[:, 0].astype(int), minlength=num_classes)[:num_classes]


def argmax_map(logits):
    """logits (K, G, G) -> mã lớp (G, G). Khi hai lớp bằng điểm, chọn chỉ số NHỎ hơn
    (np.argmax lấy vị trí lớn nhất đầu tiên). RTL phải theo đúng quy tắc này để khớp từng bit."""
    return np.argmax(logits, axis=0)
