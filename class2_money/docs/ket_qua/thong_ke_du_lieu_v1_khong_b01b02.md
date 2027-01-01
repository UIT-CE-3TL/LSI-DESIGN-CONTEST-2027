# Thống kê dữ liệu (tự sinh)

> `python model/du_lieu/thong_ke_du_lieu.py --sources pub_anh10010,pub_trongdat102,pub_monhauvd,pub_blindtrix,pub_hoang1910,single_b04`. Đếm trực tiếp từ file `.npz`, không sửa tay. Nguồn gốc và giấy phép từng bộ: `docs/version1/DU_LIEU_V1.md`.

## 1. Theo nguồn

| Nguồn | Train | Val | Test | Tổng |
|---|---|---|---|---|
| `pub_anh10010` | 3,918 | 748 | 0 | 4,666 |
| `pub_trongdat102` | 3,065 | 605 | 0 | 3,670 |
| `pub_monhauvd` | 5,547 | 1,011 | 0 | 6,558 |
| `pub_blindtrix` | 13,374 | 3,805 | 0 | 17,179 |
| `pub_hoang1910` | 0 | 0 | 3,939 | 3,939 |
| `single_b04` | 2,180 | 0 | 2,245 | 4,425 |
| **Cộng** | **28,084** | **6,169** | **6,184** | **40,437** |

## 2. Theo nguồn, tập và lớp

| Nguồn | Tập | nền | 1.000 | 2.000 | 5.000 | 10.000 | 20.000 | 50.000 | 100.000 | 200.000 | 500.000 | Tổng |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `pub_anh10010` | train | 0 | 505 | 224 | 363 | 557 | 409 | 434 | 375 | 485 | 566 | 3,918 |
| `pub_anh10010` | val | 0 | 88 | 44 | 88 | 88 | 88 | 88 | 88 | 88 | 88 | 748 |
| `pub_trongdat102` | train | 784 | 0 | 0 | 0 | 784 | 713 | 784 | 0 | 0 | 0 | 3,065 |
| `pub_trongdat102` | val | 144 | 0 | 0 | 0 | 176 | 132 | 153 | 0 | 0 | 0 | 605 |
| `pub_monhauvd` | train | 930 | 530 | 525 | 530 | 522 | 502 | 511 | 505 | 504 | 488 | 5,547 |
| `pub_monhauvd` | val | 174 | 70 | 80 | 77 | 87 | 101 | 109 | 104 | 98 | 111 | 1,011 |
| `pub_blindtrix` | train | 1479 | 1209 | 1320 | 1269 | 1345 | 1362 | 1306 | 1298 | 1439 | 1347 | 13,374 |
| `pub_blindtrix` | val | 394 | 405 | 347 | 325 | 391 | 433 | 367 | 356 | 389 | 398 | 3,805 |
| `pub_hoang1910` | test | 847 | 362 | 329 | 340 | 343 | 336 | 339 | 349 | 343 | 351 | 3,939 |
| `single_b04` | train | 196 | 243 | 251 | 0 | 223 | 248 | 241 | 278 | 268 | 232 | 2,180 |
| `single_b04` | test | 126 | 258 | 239 | 212 | 261 | 249 | 229 | 251 | 205 | 215 | 2,245 |

## 3. Video tự quay theo buổi và cảnh

| Nguồn | Buổi | Cảnh | Tập | Số video | Khung có tiền | Khung nền | Tổng khung |
|---|---|---|---|---|---|---|---|
| `single_b04` | b04 | codinh | test | 9 | 2,119 | 0 | 2,119 |
| `single_b04` | b04 | codinh | train | 8 | 1,984 | 0 | 1,984 |
| `single_b04` | b04 | trong | train | 1 | 0 | 196 | 196 |
| `single_b04` | b04 | trongtay | test | 1 | 0 | 126 | 126 |

## 4. Từng video tự quay

| Video | Tập | Khung có tiền | Khung nền |
|---|---|---|---|
| `100000_t07_b04_ban_codinh` | train | 278 | 0 |
| `100000_t08_b04_ban_codinh` | test | 251 | 0 |
| `10000_t07_b04_ban_codinh` | train | 223 | 0 |
| `10000_t08_b04_ban_codinh` | test | 261 | 0 |
| `1000_t07_b04_ban_codinh` | train | 243 | 0 |
| `1000_t08_b04_ban_codinh` | test | 258 | 0 |
| `200000_t07_b04_ban_codinh` | train | 268 | 0 |
| `200000_t08_b04_ban_codinh` | test | 205 | 0 |
| `20000_t07_b04_ban_codinh` | train | 248 | 0 |
| `20000_t08_b04_ban_codinh` | test | 249 | 0 |
| `2000_t07_b04_ban_codinh` | train | 251 | 0 |
| `2000_t08_b04_ban_codinh` | test | 239 | 0 |
| `500000_t07_b04_ban_codinh` | train | 232 | 0 |
| `500000_t08_b04_ban_codinh` | test | 215 | 0 |
| `50000_t07_b04_ban_codinh` | train | 241 | 0 |
| `50000_t08_b04_ban_codinh` | test | 229 | 0 |
| `5000_t07_b04_ban_codinh` | test | 212 | 0 |
| `nen_x_b04_ban_trong` | train | 0 | 196 |
| `nen_x_b04_ban_trongtay` | test | 0 | 126 |
