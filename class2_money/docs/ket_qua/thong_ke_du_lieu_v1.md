# Thống kê dữ liệu (tự sinh)

> `python model/du_lieu/thong_ke_du_lieu.py --sources pub_anh10010,pub_blindtrix,pub_hoang1910,pub_monhauvd,pub_trongdat102,single,single_b04`. Đếm trực tiếp từ file `.npz`, không sửa tay. Nguồn gốc và giấy phép từng bộ: `docs/version1/DU_LIEU_V1.md`.

## 1. Theo nguồn

| Nguồn | Train | Val | Test | Tổng |
|---|---|---|---|---|
| `pub_anh10010` | 3,918 | 748 | 0 | 4,666 |
| `pub_blindtrix` | 13,374 | 3,805 | 0 | 17,179 |
| `pub_hoang1910` | 0 | 0 | 3,939 | 3,939 |
| `pub_monhauvd` | 5,547 | 1,011 | 0 | 6,558 |
| `pub_trongdat102` | 3,065 | 605 | 0 | 3,670 |
| `single` | 25,854 | 7,624 | 20,140 | 53,618 |
| `single_b04` | 2,180 | 0 | 2,245 | 4,425 |
| **Cộng** | **53,938** | **13,793** | **26,324** | **94,055** |

## 2. Theo nguồn, tập và lớp

| Nguồn | Tập | nền | 1.000 | 2.000 | 5.000 | 10.000 | 20.000 | 50.000 | 100.000 | 200.000 | 500.000 | Tổng |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `pub_anh10010` | train | 0 | 505 | 224 | 363 | 557 | 409 | 434 | 375 | 485 | 566 | 3,918 |
| `pub_anh10010` | val | 0 | 88 | 44 | 88 | 88 | 88 | 88 | 88 | 88 | 88 | 748 |
| `pub_blindtrix` | train | 1479 | 1209 | 1320 | 1269 | 1345 | 1362 | 1306 | 1298 | 1439 | 1347 | 13,374 |
| `pub_blindtrix` | val | 394 | 405 | 347 | 325 | 391 | 433 | 367 | 356 | 389 | 398 | 3,805 |
| `pub_hoang1910` | test | 847 | 362 | 329 | 340 | 343 | 336 | 339 | 349 | 343 | 351 | 3,939 |
| `pub_monhauvd` | train | 930 | 530 | 525 | 530 | 522 | 502 | 511 | 505 | 504 | 488 | 5,547 |
| `pub_monhauvd` | val | 174 | 70 | 80 | 77 | 87 | 101 | 109 | 104 | 98 | 111 | 1,011 |
| `pub_trongdat102` | train | 784 | 0 | 0 | 0 | 784 | 713 | 784 | 0 | 0 | 0 | 3,065 |
| `pub_trongdat102` | val | 144 | 0 | 0 | 0 | 176 | 132 | 153 | 0 | 0 | 0 | 605 |
| `single` | train | 922 | 2685 | 2923 | 2815 | 2649 | 2608 | 2639 | 2494 | 2621 | 3498 | 25,854 |
| `single` | val | 388 | 715 | 720 | 745 | 755 | 744 | 796 | 760 | 758 | 1243 | 7,624 |
| `single` | test | 829 | 2214 | 2053 | 2138 | 2189 | 1772 | 2171 | 2210 | 2315 | 2249 | 20,140 |
| `single_b04` | train | 196 | 243 | 251 | 0 | 223 | 248 | 241 | 278 | 268 | 232 | 2,180 |
| `single_b04` | test | 126 | 258 | 239 | 212 | 261 | 249 | 229 | 251 | 205 | 215 | 2,245 |

## 3. Video tự quay theo buổi và cảnh

| Nguồn | Buổi | Cảnh | Tập | Số video | Khung có tiền | Khung nền | Tổng khung |
|---|---|---|---|---|---|---|---|
| `single` | b01 | ghe | train | 27 | 10,690 | 67 | 10,757 |
| `single` | b01 | ghe | val | 10 | 3,477 | 381 | 3,858 |
| `single` | b01 | toi | train | 12 | 3,648 | 371 | 4,019 |
| `single` | b01 | toi | val | 1 | 419 | 6 | 425 |
| `single` | b01 | tuong | train | 28 | 10,594 | 484 | 11,078 |
| `single` | b01 | tuong | val | 9 | 3,340 | 1 | 3,341 |
| `single` | b02 | bancong | test | 19 | 12,956 | 451 | 13,407 |
| `single` | b02 | bep | test | 18 | 6,355 | 378 | 6,733 |
| `single_b04` | b04 | codinh | test | 9 | 2,119 | 0 | 2,119 |
| `single_b04` | b04 | codinh | train | 8 | 1,984 | 0 | 1,984 |
| `single_b04` | b04 | trong | train | 1 | 0 | 196 | 196 |
| `single_b04` | b04 | trongtay | test | 1 | 0 | 126 | 126 |

## 4. Từng video tự quay

| Video | Tập | Khung có tiền | Khung nền |
|---|---|---|---|
| `100000_t01_b01_thang_ghe` | train | 408 | 6 |
| `100000_t01_b01_thang_toi` | train | 330 | 1 |
| `100000_t01_b01_thang_tuong` | train | 380 | 16 |
| `100000_t02_b01_thang_ghe` | train | 381 | 1 |
| `100000_t02_b01_thang_tuong` | train | 368 | 0 |
| `100000_t03_b01_thang_ghe` | train | 381 | 0 |
| `100000_t03_b01_thang_tuong` | train | 246 | 16 |
| `100000_t04_b01_thang_ghe` | val | 394 | 0 |
| `100000_t04_b01_thang_tuong` | val | 366 | 0 |
| `100000_t05_b02_thang_bancong` | test | 741 | 0 |
| `100000_t05_b02_thang_bep` | test | 358 | 0 |
| `100000_t06_b02_thang_bancong` | test | 737 | 0 |
| `100000_t06_b02_thang_bep` | test | 374 | 0 |
| `10000_t01_b01_thang_ghe` | train | 409 | 0 |
| `10000_t01_b01_thang_toi` | train | 313 | 0 |
| `10000_t01_b01_thang_tuong` | train | 352 | 6 |
| `10000_t02_b01_thang_ghe` | train | 424 | 11 |
| `10000_t02_b01_thang_tuong` | train | 346 | 0 |
| `10000_t03_b01_thang_ghe` | train | 419 | 0 |
| `10000_t03_b01_thang_tuong` | train | 386 | 0 |
| `10000_t04_b01_thang_ghe` | val | 384 | 0 |
| `10000_t04_b01_thang_tuong` | val | 371 | 0 |
| `10000_t05_b02_thang_bancong` | test | 712 | 1 |
| `10000_t05_b02_thang_bep` | test | 375 | 0 |
| `10000_t06_b02_thang_bancong` | test | 701 | 0 |
| `10000_t06_b02_thang_bep` | test | 401 | 0 |
| `1000_t01_b01_thang_ghe` | train | 404 | 1 |
| `1000_t01_b01_thang_toi` | train | 378 | 1 |
| `1000_t01_b01_thang_tuong` | train | 381 | 6 |
| `1000_t02_b01_thang_ghe` | train | 388 | 6 |
| `1000_t02_b01_thang_tuong` | train | 369 | 6 |
| `1000_t03_b01_thang_ghe` | train | 380 | 0 |
| `1000_t03_b01_thang_tuong` | train | 385 | 0 |
| `1000_t04_b01_thang_ghe` | val | 379 | 0 |
| `1000_t04_b01_thang_tuong` | val | 336 | 0 |
| `1000_t05_b02_thang_bancong` | test | 717 | 0 |
| `1000_t05_b02_thang_bep` | test | 378 | 0 |
| `1000_t06_b02_thang_bancong` | test | 744 | 0 |
| `1000_t06_b02_thang_bep` | test | 375 | 0 |
| `200000_t01_b01_thang_ghe` | train | 407 | 6 |
| `200000_t01_b01_thang_toi` | train | 311 | 6 |
| `200000_t01_b01_thang_tuong` | train | 372 | 6 |
| `200000_t02_b01_thang_ghe` | train | 350 | 0 |
| `200000_t02_b01_thang_tuong` | train | 371 | 0 |
| `200000_t03_b01_thang_ghe` | train | 397 | 0 |
| `200000_t03_b01_thang_tuong` | train | 413 | 0 |
| `200000_t04_b01_thang_ghe` | val | 380 | 0 |
| `200000_t04_b01_thang_tuong` | val | 378 | 0 |
| `200000_t05_b02_thang_bancong` | test | 784 | 0 |
| `200000_t05_b02_thang_bep` | test | 374 | 0 |
| `200000_t06_b02_thang_bancong` | test | 769 | 0 |
| `200000_t06_b02_thang_bep` | test | 388 | 0 |
| `20000_t01_b01_thang_ghe` | train | 431 | 0 |
| `20000_t01_b01_thang_toi` | train | 314 | 1 |
| `20000_t01_b01_thang_tuong` | train | 357 | 6 |
| `20000_t02_b01_thang_ghe` | train | 372 | 0 |
| `20000_t02_b01_thang_tuong` | train | 390 | 0 |
| `20000_t03_b01_thang_ghe` | train | 373 | 0 |
| `20000_t03_b01_thang_tuong` | train | 371 | 11 |
| `20000_t04_b01_thang_ghe` | val | 374 | 0 |
| `20000_t04_b01_thang_tuong` | val | 370 | 0 |
| `20000_t05_b02_thang_bancong` | test | 733 | 0 |
| `20000_t06_b02_thang_bancong` | test | 669 | 0 |
| `20000_t06_b02_thang_bep` | test | 370 | 0 |
| `2000_t01_b01_thang_ghe` | train | 410 | 0 |
| `2000_t01_b01_thang_toi` | train | 310 | 1 |
| `2000_t01_b01_thang_tuong` | train | 701 | 42 |
| `2000_t02_b01_thang_ghe` | train | 398 | 6 |
| `2000_t02_b01_thang_tuong` | train | 383 | 0 |
| `2000_t03_b01_thang_ghe` | train | 362 | 0 |
| `2000_t03_b01_thang_tuong` | train | 359 | 0 |
| `2000_t04_b01_thang_ghe` | val | 385 | 0 |
| `2000_t04_b01_thang_tuong` | val | 335 | 0 |
| `2000_t05_b02_thang_bancong` | test | 679 | 16 |
| `2000_t05_b02_thang_bep` | test | 337 | 0 |
| `2000_t06_b02_thang_bancong` | test | 678 | 16 |
| `2000_t06_b02_thang_bep` | test | 359 | 0 |
| `500000_t01_b01_thang_ghe` | train | 410 | 6 |
| `500000_t01_b01_thang_toi` | train | 326 | 1 |
| `500000_t01_b01_thang_tuong` | train | 425 | 1 |
| `500000_t02_b01_thang_ghe` | train | 407 | 6 |
| `500000_t02_b01_thang_toi` | train | 323 | 0 |
| `500000_t02_b01_thang_tuong` | train | 405 | 1 |
| `500000_t03_b01_thang_ghe` | train | 410 | 6 |
| `500000_t03_b01_thang_toi` | train | 402 | 1 |
| `500000_t03_b01_thang_tuong` | train | 390 | 1 |
| `500000_t04_b01_thang_ghe` | val | 428 | 6 |
| `500000_t04_b01_thang_toi` | val | 419 | 6 |
| `500000_t04_b01_thang_tuong` | val | 396 | 1 |
| `500000_t05_b02_thang_bancong` | test | 752 | 0 |
| `500000_t05_b02_thang_bep` | test | 397 | 0 |
| `500000_t06_b02_thang_bancong` | test | 722 | 31 |
| `500000_t06_b02_thang_bep` | test | 378 | 16 |
| `50000_t01_b01_thang_ghe` | train | 426 | 6 |
| `50000_t01_b01_thang_toi` | train | 325 | 6 |
| `50000_t01_b01_thang_tuong` | train | 348 | 12 |
| `50000_t02_b01_thang_ghe` | train | 382 | 0 |
| `50000_t02_b01_thang_tuong` | train | 376 | 0 |
| `50000_t03_b01_thang_ghe` | train | 376 | 0 |
| `50000_t03_b01_thang_tuong` | train | 406 | 0 |
| `50000_t04_b01_thang_ghe` | val | 390 | 0 |
| `50000_t04_b01_thang_tuong` | val | 406 | 0 |
| `50000_t05_b02_thang_bancong` | test | 741 | 0 |
| `50000_t05_b02_thang_bep` | test | 370 | 0 |
| `50000_t06_b02_thang_bancong` | test | 692 | 0 |
| `50000_t06_b02_thang_bep` | test | 368 | 0 |
| `5000_t01_b01_thang_ghe` | train | 407 | 0 |
| `5000_t01_b01_thang_toi` | train | 316 | 0 |
| `5000_t01_b01_thang_tuong` | train | 593 | 1 |
| `5000_t02_b01_thang_ghe` | train | 375 | 6 |
| `5000_t02_b01_thang_tuong` | train | 349 | 11 |
| `5000_t03_b01_thang_ghe` | train | 403 | 0 |
| `5000_t03_b01_thang_tuong` | train | 372 | 0 |
| `5000_t04_b01_thang_ghe` | val | 363 | 0 |
| `5000_t04_b01_thang_tuong` | val | 382 | 0 |
| `5000_t05_b02_thang_bancong` | test | 691 | 0 |
| `5000_t05_b02_thang_bep` | test | 385 | 0 |
| `5000_t06_b02_thang_bancong` | test | 694 | 0 |
| `5000_t06_b02_thang_bep` | test | 368 | 0 |
| `nen_x_b01_thang_ghe` | val | 0 | 375 |
| `nen_x_b01_thang_toi` | train | 0 | 353 |
| `nen_x_b01_thang_tuong` | train | 0 | 342 |
| `nen_x_b02_thang_bancong` | test | 0 | 387 |
| `nen_x_b02_thang_bep` | test | 0 | 362 |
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
