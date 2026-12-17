# DATA / RAW – DỮ LIỆU GỐC BẤT BIẾN (READ-ONLY)

- **Nguyên tắc bắt buộc:** Tuyệt đối không sửa, ghi đè hay xóa 10 tệp CSV gốc của dự án `CM-GRW-DA-10`.
- **Vị trí hiện tại của 10 tệp CSV gốc:** Đang được giữ nguyên vẹn tại thư mục gốc dự án (`C:\Users\cong chua sofia\Downloads\COOLMATE\*.csv`) nhằm đảm bảo không di chuyển/chạm vào dữ liệu gốc khi chưa có phê duyệt của Con người:
  1. `ad_daily_spend.csv` (132.718 bytes)
  2. `campaigns.csv` (4.371 bytes)
  3. `customers.csv` (1.576.973 bytes)
  4. `events.csv` (129.611.242 bytes)
  5. `order_items.csv` (3.348.260 bytes)
  6. `orders.csv` (5.876.947 bytes)
  7. `product_reviews.csv` (828.784 bytes)
  8. `products.csv` (3.511 bytes)
  9. `returns.csv` (483.343 bytes)
  10. `sessions.csv` (201.418.452 bytes)
- **Lưu ý triển khai:** Nếu Con người phê duyệt di chuyển 10 tệp này vào `data/raw/` trước khi chạy BG2, thao tác di chuyển sẽ kèm log kiểm chứng SHA-256 trước và sau.
