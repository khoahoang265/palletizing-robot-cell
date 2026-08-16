# HMI — Mitsubishi GOT1000

![Màn hình HMI GOT1000](../docs/images/06-hmi-got1000.jpg)

## 1. Thông tin màn hình

| Mục | Giá trị |
|-----|---------|
| Model | GOT1000 series |
| Phần mềm thiết kế | GT Designer3 |
| Tên màn hình | `ROBOT_NACHI PROGRAM` |
| Controller Type | MELSEC-Q (Q mode) |
| CPU đích | Q00UJCPU |

## 2. Bảng device tag

| Đối tượng | Kiểu GT Designer3 | Device | Kiểu dữ liệu | Ghi chú |
|-----------|-------------------|--------|--------------|---------|
| `START` | Bit Switch — Momentary | `M0` | Bit | Đề xuất |
| `STOP` | Bit Switch — Momentary | `M1` | Bit | Đề xuất |
| `RESET` | Bit Switch — Momentary | `M2` | Bit | Đề xuất |
| `CTN_1` | Numerical Display | `D10` | Word (unsigned) | Đề xuất |
| `CTN_2` | Numerical Display | `D11` | Word (unsigned) | Đề xuất — đếm 0…27 |
| Đèn RUNNING | Lamp Display (Bit) | `Y40` | Bit | ✅ Có trong bảng I/O gốc |

> ⚠️ Các device `M0`, `M1`, `M2`, `D10`, `D11` là **đề xuất** để chương trình PLC tham chiếu trong repo chạy được. Báo cáo gốc chỉ ghi tên đối tượng trên màn hình, không ghi địa chỉ device. Đối chiếu lại với project GT Designer3 thực tế.

## 3. Thuộc tính từng đối tượng

### 3.1 Nút `START`

| Thuộc tính | Giá trị |
|------------|---------|
| Switch Action | Momentary |
| Device | `M0` |
| Shape | Rectangle, viền cam |
| Text | `START` |
| Text Color | Trắng |

### 3.2 Nút `STOP`

| Thuộc tính | Giá trị |
|------------|---------|
| Switch Action | Momentary |
| Device | `M1` |
| Shape | Rectangle, viền cam |
| Text | `STOP` |

### 3.3 Nút `RESET`

| Thuộc tính | Giá trị |
|------------|---------|
| Switch Action | Momentary |
| Device | `M2` |
| Shape | Rectangle, viền cam |
| Text | `RESET` |

### 3.4 Hiển thị `CTN_1` / `CTN_2`

| Thuộc tính | Giá trị |
|------------|---------|
| Object | Numerical Display |
| Device | `D10` / `D11` |
| Data Type | Unsigned BIN 16-bit |
| Số chữ số | 3 |
| Alignment | Center |

### 3.5 Đèn RUNNING

| Thuộc tính | Giá trị |
|------------|---------|
| Object | Lamp Display (Bit) |
| Device | `Y40` |
| Shape | Circle |
| Màu khi OFF | Xám / tối |
| Màu khi ON | **Cam** |

## 4. Nguyên tắc thiết kế được áp dụng

| Nguyên tắc | Cách áp dụng trong màn hình này |
|-----------|--------------------------------|
| Nút lệnh dùng Momentary, không dùng Alternate | PLC chốt trạng thái bằng `SET`/`RST`; bit HMI chỉ là *sự kiện*, tránh lệch trạng thái khi máy dừng vì lý do khác |
| Tách biệt vùng điều khiển và vùng hiển thị | Nút bấm bên trái, bộ đếm bên phải — người vận hành không chạm nhầm khi đọc số |
| Đèn trạng thái ở vị trí dễ thấy nhất | Đèn RUNNING đặt góc dưới-phải, kích thước lớn, màu tương phản cao |
| Không đặt E-Stop trên màn hình cảm ứng | E-Stop là nút cơ khí đấu cứng vào mạch an toàn, độc lập với PLC/HMI |

## 5. Các bước nạp màn hình

1. Mở GT Designer3 → `Project → New` → chọn model **GOT1000** và độ phân giải khớp màn hình thật.
2. `Common → Controller Setting` → chọn **MELSEC-Q** và kiểu kết nối theo cáp đang dùng.
3. Vẽ các đối tượng theo bảng ở mục 2, gán device cho từng đối tượng.
4. `Tools → Data Check` — kiểm tra không còn đối tượng nào thiếu device.
5. `Communication → Write to GOT` → chọn cổng → nạp.
6. **Kiểm tra online:** nhấn `START` trên HMI, mở GX Works2 `Online → Monitor` và xác nhận bit `M0` lên đúng 1 scan.

## 6. Đề xuất mở rộng

| Đối tượng đề xuất | Kiểu | Device | Lý do |
|-------------------|------|--------|-------|
| Đèn `PALLET FULL` | Lamp | `M40` | Nhắc thay pallet khi đủ 27 sản phẩm |
| Hiển thị bước hiện tại | Numerical / Comment | `D20` | Chẩn đoán nhanh khi hệ thống "đứng" |
| Đèn lỗi robot Nachi | Lamp | — | Biết robot nào lỗi mà không cần ra xem controller |
| Đèn lỗi băng tải (watchdog `T2`) | Lamp | `T2` | Phát hiện kẹt phôi |
| Màn hình cài đặt tốc độ băng tải | Numerical Input | `D30` | Tinh chỉnh nhịp sản xuất không cần sửa chương trình |

---

**Xem thêm:** [Thiết kế giao diện HMI](../docs/05-hmi-design.md) · [Chương trình PLC](../plc/README.md)
