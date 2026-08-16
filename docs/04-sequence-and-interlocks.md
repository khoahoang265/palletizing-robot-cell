# 04 — Đặc tả trình tự vận hành & khóa liên động

## 1. Quy trình 5 bước

### Bước 1 — Cấp liệu & phát hiện sản phẩm

- Sản phẩm đi vào vị trí gắp qua băng tải đầu vào.
- Cảm biến `X22` phát hiện: **có** / **không có** sản phẩm.

**Điều kiện chuyển bước:** `X22 = ON`

---

### Bước 2 — Robot Nachi Pick & Place

Robot nhận tín hiệu từ PLC:
- Vị trí sản phẩm
- Trạng thái sẵn sàng của băng tải trung chuyển

Robot thực hiện:
1. Di chuyển đến vị trí Pick
2. Gắp sản phẩm
3. Di chuyển đến vị trí đặt
4. Thả sản phẩm lên băng tải trung chuyển
5. Trở về vị trí Home

Sau khi hoàn tất: Robot Nachi gửi tín hiệu về PLC (`O13` → `X6C`).

**Điều kiện chuyển bước:** `X6C = ON` (cycle done)

---

### Bước 3 — Conveyor trung chuyển

Băng tải chạy khi:
- Có sản phẩm **và** robot pallet sẵn sàng

Băng tải dừng khi:
- Sản phẩm chạm cảm biến giới hạn `X23`

Chức năng:
- Vận chuyển sản phẩm đến khu vực xếp pallet
- Điều tiết khoảng cách giữa các sản phẩm

**Điều kiện chuyển bước:** `X23 = ON` → `Y41 = OFF`

---

### Bước 4 — Robot xếp pallet

Robot pallet nhận tín hiệu: có sản phẩm tại vị trí pick.

Robot thực hiện:
1. Gắp sản phẩm từ conveyor (bật giác hút)
2. Tính toán vị trí xếp theo pattern 3×3
3. Đặt sản phẩm lên pallet theo lớp

Sau mỗi chu kỳ: cập nhật số lượng đã xếp (`CTN_2`). Sau mỗi 9 sản phẩm, robot tự nâng độ cao đặt lên 30 mm để sang lớp mới.

**Điều kiện chuyển bước:** robot báo hoàn tất → quay lại Bước 1

---

### Bước 5 — HMI giám sát & điều khiển

HMI đóng vai trò trung tâm tương tác người – máy.

**Hiển thị:**
- Trạng thái robot
- Trạng thái băng tải (**RUNNING**)
- Bộ đếm `CTN_1`, `CTN_2`

**Điều khiển:**
- Start / Stop hệ thống
- Reset

---

## 2. Sơ đồ trạng thái (State machine)

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> INIT: START (X20 / HMI M0)
    INIT --> S1_WAIT_PART: Khởi tạo Nachi xong
    S1_WAIT_PART --> S2_NACHI_CYCLE: X22 = ON và M30 = OFF
    S2_NACHI_CYCLE --> S3_CONVEYOR: X6C = ON
    S3_CONVEYOR --> S4_PALLET: X23 = ON, Y41 OFF
    S4_PALLET --> S5_COUNT: Robot pallet báo xong
    S5_COUNT --> S1_WAIT_PART: CTN_2 < 27
    S5_COUNT --> PALLET_FULL: CTN_2 = 27
    PALLET_FULL --> S1_WAIT_PART: RESET (M2)
    S1_WAIT_PART --> IDLE: STOP (X24 / HMI M1)
    S2_NACHI_CYCLE --> IDLE: STOP
    S3_CONVEYOR --> IDLE: STOP
    S4_PALLET --> IDLE: STOP
```

---

## 3. Điều kiện khóa liên động (Interlock)

Để hệ thống hoạt động an toàn và đồng bộ, báo cáo gốc quy định ba điều kiện:

| # | Thiết bị | Điều kiện **KHÔNG** hoạt động | Device kiểm tra |
|---|----------|-------------------------------|-----------------|
| 1 | Robot gắp (Nachi) | Conveyor trung chuyển **đầy** | `M30 = ON` → chặn `Y89` |
| 2 | Conveyor | Robot Nachi **chưa** Pick & Place xong | `X6C = OFF` → chặn `Y41` |
| 3 | Robot pallet (Mitsubishi) | **Chưa** có sản phẩm tại vị trí pick | `X23 = OFF` → chặn tín hiệu cho phép |

### 3.1 Vì sao ba điều kiện này là đủ

Mỗi điều kiện chặn đúng một loại va chạm nguy hiểm:

| Interlock | Sự cố được ngăn chặn | Hậu quả nếu thiếu |
|-----------|----------------------|-------------------|
| #1 | Nachi thả sản phẩm khi băng tải chưa trống | Sản phẩm chồng lên nhau, kẹt băng tải, robot va vào sản phẩm cũ |
| #2 | Băng tải chạy khi tay gắp Nachi còn trong vùng thả | Va chạm cơ khí giữa băng tải/sản phẩm và tay gắp — hư hỏng tool |
| #3 | Mitsubishi hạ giác hút xuống vị trí trống | Hút hụt, chu kỳ sau đặt "sản phẩm ảo" lên pallet, lệch toàn bộ pattern |

### 3.2 Sơ đồ vùng loại trừ lẫn nhau

```mermaid
flowchart TB
    subgraph Z1["Vùng thả của Nachi"]
        direction LR
        A["Tay gắp Nachi"] -.xung đột.- B["Băng tải đang chạy"]
    end
    subgraph Z2["Vùng gắp của Mitsubishi"]
        direction LR
        C["Giác hút Mitsubishi"] -.xung đột.- D["Sản phẩm đang di chuyển"]
    end

    Z1 -->|"Interlock #2:<br/>X6C phải ON"| Z2
    Z2 -->|"Interlock #1:<br/>M30 phải OFF"| Z1
```

Hai vùng nguy hiểm được **tách biệt về thời gian** chứ không phải về không gian: tại mọi thời điểm chỉ một trong hai robot được phép ở trong vùng băng tải. Đây là cách xử lý đúng khi không có rào chắn cơ khí giữa hai robot.

---

## 4. Chu trình lặp (Cycle)

```
Cấp liệu → Robot Nachi gắp → Conveyor → Robot Mitsubishi → Xếp pallet → Lặp lại
```

Một chu trình đầy đủ (full pallet) = **27 chu kỳ đơn** — 3 lớp × 9 vị trí.

## 5. Xử lý sự kiện đặc biệt

| Sự kiện | Xử lý mong đợi |
|---------|----------------|
| Nhấn `STOP` giữa chu kỳ | Robot hoàn tất động tác hiện tại rồi dừng ở Home; băng tải dừng ngay; đèn RUNNING tắt |
| Pallet đầy (`CTN_2 = 27`) | Robot Mitsubishi gặp lệnh `HLT` và dừng; chờ người vận hành thay pallet và nhấn `RESET` |
| Không có sản phẩm tại `X22` | Hệ thống chờ ở bước 1, không báo lỗi (chờ cấp phôi) |
| Sản phẩm không tới `X23` sau thời gian định trước | *(Đề xuất bổ sung)* Timer giám sát → báo lỗi kẹt băng tải |
| Nhấn E-Stop | Cắt nguồn servo cả hai robot ngay lập tức; cần `RESET` và khởi tạo lại để chạy tiếp |

> 💡 **Đề xuất nâng cấp:** hệ thống hiện chưa có timer giám sát thời gian chu kỳ (watchdog). Bổ sung một timer ~10 s cho bước băng tải và ~15 s cho mỗi chu kỳ robot sẽ giúp phát hiện kẹt phôi hoặc lỗi robot mà không cần người vận hành đứng canh.

---

**Xem tiếp:** [05 — Thiết kế giao diện HMI](05-hmi-design.md)
