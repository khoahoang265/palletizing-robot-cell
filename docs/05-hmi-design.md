# 05 — Thiết kế giao diện HMI GOT1000

## 1. Màn hình thực tế

![Màn hình HMI GOT1000](images/06-hmi-got1000.jpg)

Tiêu đề màn hình: **`ROBOT_NACHI PROGRAM`**

## 2. Bố cục màn hình

```
┌──────────────────────────────────────────────────────┐
│              ROBOT_NACHI  PROGRAM                    │
│                                                      │
│   ┌────────┐    ┌────────┐      ┌──────────────┐     │
│   │ START  │    │  STOP  │      │    CTN_1     │     │
│   └────────┘    └────────┘      └──────────────┘     │
│                                                      │
│              ┌────────┐         ┌──────────────┐     │
│              │ RESET  │         │    CTN_2     │     │
│              └────────┘         └──────────────┘     │
│                                                      │
│                                        ●  RUNNING    │
│                                      (đèn tròn cam)  │
└──────────────────────────────────────────────────────┘
```

## 3. Danh sách đối tượng

| Đối tượng | Kiểu GT Designer3 | Device đề xuất | Chức năng |
|-----------|-------------------|----------------|-----------|
| `START` | Bit Switch — Momentary | `M0` | Khởi động chu trình tự động |
| `STOP` | Bit Switch — Momentary | `M1` | Dừng chu trình |
| `RESET` | Bit Switch — Momentary | `M2` | Xóa lỗi, reset bộ đếm và trạng thái |
| `CTN_1` | Numerical Display | `D10` | Số sản phẩm Robot Nachi đã Pick & Place |
| `CTN_2` | Numerical Display | `D11` | Số sản phẩm đã xếp lên pallet (0…27) |
| Đèn tròn cam | Lamp Display (Bit) | `Y40` | Đèn **RUNNING** — hệ thống đang chạy |
| Tiêu đề | Text / Comment | — | `ROBOT_NACHI PROGRAM` |

> ⚠️ Các địa chỉ device (`M0`, `M1`, `M2`, `D10`, `D11`) là **đề xuất** — báo cáo gốc không ghi rõ. Riêng `Y40` (đèn RUNNING) là địa chỉ có thật từ bảng I/O.

## 4. Vì sao dùng Momentary thay vì Alternate

Cả ba nút `START` / `STOP` / `RESET` nên đặt kiểu **Momentary** (nhấn giữ = ON, nhả = OFF):

- Chương trình PLC dùng lệnh `PLS` để bắt cạnh lên, sau đó tự chốt trạng thái bằng `SET`/`RST`. Bit HMI chỉ đóng vai trò *sự kiện*, không phải *trạng thái*.
- Nếu dùng Alternate (toggle), trạng thái thật của hệ thống và trạng thái nút trên màn hình sẽ lệch nhau khi PLC dừng chu trình vì lý do khác (E-Stop, lỗi robot) — người vận hành nhìn thấy nút vẫn "ON" trong khi máy đã dừng.
- Momentary cũng an toàn hơn khi HMI mất kết nối giữa chừng: bit không bị kẹt ở trạng thái ON.

## 5. Cấu hình kết nối GOT ↔ PLC

| Mục | Giá trị |
|-----|---------|
| Model GOT | GOT1000 series |
| Controller Type | MELSEC-Q (Q mode) |
| Giao thức | Bus connection / RS-422 trực tiếp CPU |
| CPU đích | Q00UJCPU |

**Các bước nạp màn hình:**

1. Mở GT Designer3, tạo project mới → chọn đúng model GOT1000 và độ phân giải màn hình.
2. `Common → Controller Setting` → chọn **MELSEC-Q** và kiểu kết nối tương ứng với cáp đang dùng.
3. Vẽ các đối tượng theo bảng ở mục 3, gán device cho từng đối tượng.
4. `Communication → Write to GOT` → chọn cổng và nạp.
5. Kiểm tra online: nhấn `START` trên HMI và xác nhận bit `M0` lên trong GX Works2 (`Online → Monitor`).

## 6. Đề xuất mở rộng màn hình

Màn hình hiện tại đủ cho bài đánh giá, nhưng khi đưa vào vận hành thực tế nên bổ sung:

| Đối tượng đề xuất | Kiểu | Lý do |
|-------------------|------|-------|
| Đèn báo lỗi robot Nachi / Mitsubishi | Lamp | Người vận hành biết robot nào lỗi mà không cần ra xem controller |
| Hiển thị bước chu trình hiện tại | Numerical / Comment display | Chẩn đoán nhanh khi hệ thống "đứng" — biết đang kẹt ở bước nào |
| Hiển thị **lớp đang xếp** (1/2/3) | Numerical display | Người vận hành biết pallet còn bao nhiêu lớp nữa mới đầy |
| Đèn `PALLET FULL` | Lamp (`M40`) | Nhắc thay pallet khi đủ 27 sản phẩm |
| Nút `EMERGENCY` (chỉ hiển thị trạng thái) | Lamp | Không nên đặt E-Stop trên HMI cảm ứng — E-Stop phải là nút cơ khí |
| Màn hình cài đặt tốc độ băng tải | Numerical input | Tinh chỉnh nhịp sản xuất không cần sửa chương trình |

> ⚠️ **Nguyên tắc an toàn:** không bao giờ đặt chức năng **dừng khẩn cấp** lên màn hình cảm ứng. E-Stop phải là nút nhấn cơ khí đấu cứng vào mạch an toàn, độc lập hoàn toàn với PLC và HMI. Nút `STOP` trên HMI là *dừng chu trình*, không phải *dừng khẩn cấp* — đây là hai khái niệm khác nhau.

---

**Xem tiếp:** [06 — Thuật toán xếp pallet 3×3 nhiều lớp](06-palletizing-pattern.md)
