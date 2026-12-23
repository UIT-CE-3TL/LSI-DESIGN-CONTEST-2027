# Chế độ 1 trọn chuỗi trên video tự quay (val)

> Tự sinh bởi `python model/che_do_2/doc_mot_to.py --finder L8_96g_tq --clf M16_64c_cat --thang M16_64c_ck3_s2 --split val`; 3816 khung (1/2); hệ số cạnh L8 1.17. Rủi ro = tỉ lệ đọc SAI mệnh giá trong các khung có tiền được đọc (lớp ≠ nền, margin ≥ T).

| Cách | Điều kiện | Số khung | Đúng % | Đọc ra mệnh giá khác % (khung có tiền) | Khung nền đúng % | Độ phủ % ở T | Rủi ro % ở T | Thấy tờ % (khung có tiền) |
|---|---|---|---|---|---|---|---|---|
| chuoi | ghe | 1931 | **33.5** | 6.3 | 100.0 | 22.5 | 5.1 | 33.0 |
| chuoi | toi | 213 | **44.1** | 10.0 | 100.0 | 41.0 | 5.8 | 54.3 |
| chuoi | tuong | 1672 | **24.2** | 7.8 | 100.0 | 21.4 | 8.1 | 34.2 |
| chuoi | (tất cả) | 3816 | **30.0** | 7.2 | 100.0 | 23.1 | 6.5 | 34.8 |
| hop_gv | ghe | 1931 | **56.7** | 10.2 | 14.7 | 51.7 | 4.4 | 72.9 |
| hop_gv | toi | 213 | **74.2** | 12.4 | 100.0 | 66.2 | 1.4 | 88.6 |
| hop_gv | tuong | 1672 | **65.0** | 18.7 | 100.0 | 56.3 | 6.5 | 86.4 |
| hop_gv | (tất cả) | 3816 | **61.3** | 14.2 | 16.4 | 54.6 | 5.2 | 80.0 |
| thang | ghe | 1931 | **69.6** | 30.4 | 100.0 | 50.5 | 7.6 | 100.0 |
| thang | toi | 213 | **88.3** | 11.4 | 100.0 | 76.7 | 1.9 | 100.0 |
| thang | tuong | 1672 | **60.2** | 39.7 | 100.0 | 47.0 | 12.7 | 100.0 |
| thang | (tất cả) | 3816 | **66.5** | 33.6 | 100.0 | 50.4 | 9.3 | 100.0 |
