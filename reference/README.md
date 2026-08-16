# Nguồn tư liệu

Thư mục này **không chứa file tài liệu gốc** — các file gốc đều mang thông tin cá nhân nên đã được loại khỏi repository. Toàn bộ nội dung kỹ thuật đã được trích xuất và biên soạn lại trong `docs/`, `plc/`, `robot-nachi/` và `robot-mitsubishi/`.

## Các nguồn đã dùng

| Nguồn | Đóng góp vào repository |
|-------|-------------------------|
| Bản PDF khung báo cáo đánh giá kỹ năng (9 trang A4) | Đề bài, mô tả quy trình 5 bước, 3 điều kiện interlock, bảng I/O đầy đủ (`Y81`–`Y89`) |
| Bản `.docx` báo cáo cuối khoá (18 MB) | 9 ảnh ladder GX Works2 → [`docs/07-plc-ladder.md`](../docs/07-plc-ladder.md) và [`plc/main_ladder.il`](../plc/main_ladder.il) |
| Ảnh chụp Teach Pendant Nachi | Chương trình `GAP VAT` 21 bước → [`robot-nachi/prog5_GAP_VAT.job`](../robot-nachi/prog5_GAP_VAT.job) |
| Mã nguồn MELFA BASIC IV do người dùng cung cấp | Chương trình xếp pallet 3 lớp → [`robot-mitsubishi/palletizing_multilayer.prg`](../robot-mitsubishi/palletizing_multilayer.prg) |
| Ảnh chụp hiện trường & video vận hành | Model thiết bị, bố trí cell, giao diện HMI → `docs/images/` |

## Cấu trúc tài liệu gốc

**Tiêu đề:** Đánh giá kỹ năng — “Lập trình điều khiển hệ thống tự động hóa với Robot”
**Đơn vị:** Trung tâm Đào tạo — Ban Quản lý Khu Công nghệ cao TP. Hồ Chí Minh (SHTP)

Báo cáo gồm 8 phần:

| # | Mục | Đã chuyển sang |
|:-:|-----|----------------|
| 1 | Yêu cầu đề bài | [`README.md`](../README.md) §1 |
| 2 | Mô tả quy trình hoạt động hệ thống | [`docs/01`](../docs/01-system-overview.md) · [`docs/04`](../docs/04-sequence-and-interlocks.md) |
| 3 | Phân tích thiết bị phần cứng | [`docs/02-hardware.md`](../docs/02-hardware.md) |
| 4 | Bảng tín hiệu Input – Output (PLC – Robot Nachi) | [`docs/03-io-mapping.md`](../docs/03-io-mapping.md) |
| 5 | Thiết kế màn hình giao diện HMI | [`docs/05-hmi-design.md`](../docs/05-hmi-design.md) · [`hmi/`](../hmi/README.md) |
| 6 | Lập trình chương trình PLC Mitsubishi | [`docs/07-plc-ladder.md`](../docs/07-plc-ladder.md) · [`plc/`](../plc/README.md) |
| 7 | Lập trình chương trình Robot Nachi (Pick & Place) | [`robot-nachi/`](../robot-nachi/README.md) |
| 8 | Lập trình chương trình Robot Mitsubishi (Palletizing) | [`robot-mitsubishi/`](../robot-mitsubishi/README.md) |
