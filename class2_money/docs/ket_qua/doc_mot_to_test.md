# Chế độ 1 trọn chuỗi trên video tự quay (test)

> Tự sinh bởi `python model/che_do_2/doc_mot_to.py --finder L8_96g_tq --clf M16_64c_cat --thang M16_64c_ck3_s2 --split test`; 10080 khung (1/2); hệ số cạnh L8 1.17. Rủi ro = tỉ lệ đọc SAI mệnh giá trong các khung có tiền được đọc (lớp ≠ nền, margin ≥ T).

| Cách | Điều kiện | Số khung | Đúng % | Đọc ra mệnh giá khác % (khung có tiền) | Khung nền đúng % | Độ phủ % ở T | Rủi ro % ở T | Thấy tờ % (khung có tiền) |
|---|---|---|---|---|---|---|---|---|
| chuoi | bancong | 6710 | **23.1** | 46.7 | 20.3 | 45.3 | 60.2 | 74.7 |
| chuoi | bep | 3370 | **27.8** | 12.1 | 97.9 | 22.5 | 16.2 | 50.1 |
| chuoi | (tất cả) | 10080 | **24.7** | 35.3 | 55.5 | 37.8 | 51.5 | 66.6 |
| hop_gv | bancong | 6710 | **23.4** | 41.9 | 3.1 | 34.3 | 50.7 | 76.4 |
| hop_gv | bep | 3370 | **46.1** | 25.6 | 100.0 | 44.5 | 24.0 | 73.0 |
| hop_gv | (tất cả) | 10080 | **31.0** | 36.5 | 47.1 | 37.7 | 40.3 | 75.3 |
| thang | bancong | 6710 | **32.8** | 53.6 | 2.6 | 56.1 | 53.2 | 100.0 |
| thang | bep | 3370 | **48.8** | 44.7 | 61.9 | 42.0 | 21.2 | 100.0 |
| thang | (tất cả) | 10080 | **38.1** | 50.7 | 29.6 | 51.4 | 44.6 | 100.0 |
