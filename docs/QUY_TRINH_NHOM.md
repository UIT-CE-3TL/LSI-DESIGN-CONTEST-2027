# Quy trình làm việc nhóm (áp dụng từ 01/01/2027)

**Luật chính: không ai push thẳng lên `main`.** Mọi việc làm trên branch riêng, xong thì mở Pull Request (PR), **ít nhất một người khác đồng ý** rồi mới gộp.

## 1. Các bước của một việc

| Bước | Làm gì | Ở đâu |
|---|---|---|
| 1 | Nhận việc: điền tên mình, đổi trạng thái thành "Đang làm" | Google Sheet, trang "Việc V2" |
| 2 | Tạo branch từ `main` mới nhất | Ubuntu |
| 3 | Làm, commit nhỏ, push **branch** | Ubuntu |
| 4 | Mở PR, điền mẫu có sẵn | GitHub |
| 5 | Nhắn nhóm nhờ kiểm tra, đổi trạng thái thành "Chờ duyệt" | Zalo, Sheet |
| 6 | Người khác đọc, chạy thử, bấm Approve hoặc ghi góp ý | GitHub |
| 7 | Gộp PR, đổi trạng thái thành "Xong", ghi một dòng nhật ký | GitHub, Sheet trang "Nhật ký" |

```bash
cd ~/projects/lsi-design-contest-2027
git checkout main && git pull
git checkout -b v2/doc-cua-so-9-bank      # v2/<việc ngắn, không dấu>
# ... sửa file ...
git add <file> && git commit -m "Nói ngắn đã làm gì"
git push -u origin v2/doc-cua-so-9-bank   # push BRANCH, không phải main
```

Sau khi push, GitHub hiện nút **Compare & pull request**: bấm vào, điền mẫu, chọn người kiểm tra ở mục Reviewers.

## 2. Mẫu tin nhắn Zalo

```
[V2-03] Xong: quay 30 video b05 bằng camera Pi
- Kết quả: 30 video, 9 mệnh giá, 3 tờ mỗi loại
- Xem ở: <link PR hoặc Drive>
- Nhờ: Thịnh kiểm tra giúp tên file và chia tập
- Còn vướng: thiếu tờ 5.000 thứ ba
```

## 3. Khóa `main` trên GitHub (chủ repo làm một lần)

GitHub → repo → **Settings** → **Rules** → **Rulesets** → **New branch ruleset** → đặt tên `bao-ve-main` → Enforcement status: **Active** →
Target branches: **Include default branch** → tick **Require a pull request before merging**, Required approvals = **1** → **Create**.

Sau bước này `git push origin main` sẽ bị từ chối, đúng như nhóm muốn.

## 4. Không đưa lên GitHub

Video, ảnh huấn luyện, ảnh tờ tiền rõ nét cỡ lớn, checkpoint, `.bit`, mật khẩu, email và số điện thoại của người khác. Repo này ai cũng xem được.
