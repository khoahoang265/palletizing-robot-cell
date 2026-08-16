# 03 — Bảng ánh xạ tín hiệu I/O

## 1. Bảng INPUT của PLC

| Tín hiệu | Địa chỉ | Kiểu | Nguồn tín hiệu | Mô tả chức năng |
|----------|---------|------|----------------|-----------------|
| `Start` | **X20** | Bit | Nút nhấn vật lý / HMI | Khởi động chu trình tự động |
| `Stop` | **X24** | Bit | Nút nhấn vật lý / HMI | Dừng chu trình |
| `Sensor vật` | **X22** | Bit | Cảm biến quang | Phát hiện có/không có sản phẩm tại vị trí cấp phôi |
| `Sensor limits` | **X23** | Bit | Cảm biến quang | Phát hiện sản phẩm tới cuối băng tải → lệnh dừng băng tải |
| `Nachi_cycle_done` | **X6C** | Bit | Robot Nachi ngõ ra `O13` | Robot Nachi báo hoàn tất chu trình Pick & Place |

## 2. Bảng OUTPUT của PLC

| Tín hiệu | Địa chỉ PLC | Ngõ vào robot | Mô tả chức năng |
|----------|-------------|---------------|-----------------|
| `Button Motor ON` | **Y88** | Nachi `I09` | Cấp nguồn servo / bật động cơ robot |
| `Button Reset` | **Y87** | Nachi `I08` | Reset lỗi robot |
| `Button Stop` | **Y86** | Nachi `I07` | Dừng robot — **đấu qua relay (RL)** |
| `Button Start` | **Y85** | Nachi `I06` | Lệnh Start playback |
| `Button Stroke` | **Y84** | Nachi `I05` | Tín hiệu Stroke / cho phép chạy |
| `Program set bit 0` | **Y81** | Nachi `I02` | Bit chọn số hiệu chương trình |
| `Program set bit 1` | **Y82** | Nachi `I03` | Bit chọn số hiệu chương trình |
| `Lamp_Start` | **Y40** | — (đèn báo) | Đèn **RUNNING** hệ thống |
| `Conveyor` | **Y41** | — (contactor) | Cho phép băng tải chạy |
| `Nachi_Start` | **Y89** | Nachi `I10` | Trigger chu trình — robot chờ tại Step 3 `WAIT I[I10]` |

## 3. Sơ đồ đấu dây PLC ↔ Robot Nachi

```
   PLC Q00UJCPU                MM-VC300                 Controller Nachi MZ07
   ┌──────────────┐          ┌──────────┐               ┌──────────────────┐
   │          Y81 ├─────────►│ Out bit0 ├──────────────►│ I02  Prog. bit 0 │
   │          Y82 ├─────────►│ Out bit1 ├──────────────►│ I03  Prog. bit 1 │
   │          Y84 ├─────────►│ Out bit2 ├──────────────►│ I05  Stroke      │
   │          Y85 ├─────────►│ Out bit3 ├──────────────►│ I06  Start       │
   │          Y86 ├──[ RL ]─►│ Out bit4 ├──────────────►│ I07  Stop        │
   │          Y87 ├─────────►│ Out bit5 ├──────────────►│ I08  Reset       │
   │          Y88 ├─────────►│ Out bit6 ├──────────────►│ I09  Motor ON    │
   │          Y89 ├─────────►│ Out bit7 ├──────────────►│ I10  Cycle start │
   │              │          │          │               │                  │
   │          X6C │◄─────────┤ In  bit0 │◄──────────────┤ O13  Cycle done  │
   └──────────────┘          └──────────┘               └──────────────────┘
                              DC 24V
```

> ⚠️ **Về tín hiệu Stop (`Y86` → `I07`):** ngõ này được đấu **qua relay (RL)** thay vì nối trực tiếp. Lý do: ngõ vào Stop của controller robot thường là **tiếp điểm thường đóng (NC)** theo nguyên tắc fail-safe — khi mất nguồn hoặc đứt dây, robot phải dừng chứ không phải tiếp tục chạy. Relay trung gian đảo trạng thái logic và cách ly điện giữa hai hệ thống.

## 4. Chọn chương trình robot

Hai bit `Y81`/`Y82` (→ `I02`/`I03`) được PLC dùng để chọn chương trình chạy trên controller Nachi.

**Chương trình đang chạy trong hệ thống thật:**

| Mục | Giá trị |
|-----|---------|
| Số hiệu | **Program No. 5** |
| Tên | `GAP VAT` |
| Số bước | 21 steps |
| Nội dung | [`robot-nachi/prog5_GAP_VAT.job`](../robot-nachi/prog5_GAP_VAT.job) |

> ⚠️ **Điểm cần xác nhận:** hai bit chỉ mã hoá được giá trị 0–3, nhưng chương trình đang chạy là **số 5**. Điều này có nghĩa trọng số của `I02`/`I03` **không phải** bit 0 và bit 1 liên tiếp — nhiều khả năng chúng là hai bit không liền kề trong thanh ghi chọn chương trình (ví dụ bit 0 và bit 2 → `1 + 4 = 5`).
>
> Cần mở màn hình cài đặt **External Signal** trên controller Nachi để đọc chính xác trọng số từng bit. Đây là thông tin bắt buộc phải có nếu sau này muốn thêm chương trình thứ hai.

**Mở rộng:** khi cần đổi loại sản phẩm hoặc vị trí thả, chỉ cần dạy thêm chương trình mới trên robot và đổi tổ hợp bit trên PLC — không phải sửa quỹ đạo chương trình cũ.

## 5. Trình tự bắt tay (handshake) chuẩn

```mermaid
sequenceDiagram
    participant PLC
    participant NC as Controller Nachi

    Note over PLC,NC: Giai đoạn khởi tạo (chỉ chạy 1 lần khi vào Auto)
    PLC->>NC: Y87 = ON (Reset) → OFF sau 0.5 s
    PLC->>NC: Y88 = ON (Motor ON) → giữ ON
    PLC->>NC: Y81 / Y82 (chọn Program No. 5 "GAP VAT")
    PLC->>NC: Y84 = ON (Stroke / cho phép chạy)
    PLC->>NC: Y85 = ON (Start playback) → OFF sau 0.5 s
    Note over NC: Robot chạy tới Step 3 WAIT I[I10] và dừng chờ

    Note over PLC,NC: Vòng lặp chu trình (lặp lại mỗi sản phẩm)
    PLC->>NC: Y89 = ON (Nachi_Start)
    Note over NC: Step 3 thỏa mãn → chạy Step 4-16 (Pick and Place)
    Note over NC: Step 14-16 về Home TRƯỚC khi báo xong
    NC-->>PLC: Step 17 SET[O13] → X6C = ON
    PLC->>NC: Y89 = OFF (nhả trigger)
    Note over NC: Step 18 DELAY[1] - giữ tín hiệu 1 giây
    NC-->>PLC: Step 19 RESET[O13] → X6C = OFF
    Note over PLC: PLC cho băng tải chạy
```

**Điểm mấu chốt:** `Y89` phải được nhả (OFF) sau khi robot đã nhận, nếu không lệnh `WAIT I[I10]` ở chu kỳ kế tiếp sẽ thỏa mãn ngay lập tức và robot chạy khi băng tải chưa sẵn sàng.

Chương trình PLC thật xử lý việc này rất gọn: `Y89` được lái bởi bước `M16` (rung 79), mà `M16` có `ANI M17` — nên khi `X6C` lên và `M17` bật (rung 81), `M16` rớt ngay ở chu kỳ quét kế tiếp, kéo `Y89` về 0.

Phía robot, `O13` được phát dạng **xung 1 giây** (`SET` → `DELAY[1]` → `RESET`) chứ không phải mức giữ — đủ dài để PLC (chu kỳ quét ~10–50 ms) bắt được chắc chắn, nhưng vẫn về 0 trước chu kỳ sau.

## 6. Device nội bộ trong chương trình PLC thật

> ✅ Bảng này đọc trực tiếp từ 9 ảnh chụp màn hình GX Works2. Phân tích đầy đủ: [`07-plc-ladder.md`](07-plc-ladder.md)

| Device | Chức năng | Ngõ ra điều khiển |
|--------|-----------|-------------------|
| `M0` | Từ HMI — không được ghi trong ladder | `Y80` (rung 95) |
| `M10` | Cờ **IDLE** — không bước nào đang chạy | `Y41` băng tải (rung 9) |
| `M11` | Bước 1 — vào chế độ chạy | `Y88` Motor ON, `T1` |
| `M12` | Bước 2 | `Y87` Reset, `T2` |
| `M13` | Bước 3 | `Y84` Stroke, `T3` *(+`Y85` vô hiệu — xem ghi chú)* |
| `M14` | Bước 4 | `Y85` Start playback, `T4` |
| `M15` | Bước 5 — điểm vào vòng lặp | `T5` |
| `M16` | Bước 6 | `Y89` Nachi_start |
| `M17` | Bước 7 — chờ `X6C` | `Y40` đèn báo |
| `M18` | Bước 8 — chờ `X22`, khép vòng lặp | — |
| `T1`…`T4` | `K5` = 0,5 s | — |
| `T5` | `K20` = 2,0 s — đệm giữa các chu kỳ | — |

### 6.1 Các địa chỉ lệch giữa bảng I/O và chương trình

| Điểm lệch | Chi tiết |
|-----------|----------|
| `X23` | Có trong bảng I/O (`Sensor limits`) nhưng **không xuất hiện** trong bất kỳ rung nào |
| `X21` | **Được dùng** ở rung 60 làm điều kiện vào vòng lặp nhưng **không có** trong bảng I/O |
| `Y80` | Rung 95 điều khiển `Y80`, không có trong bảng I/O |
| `Y86` | Có trong bảng I/O (`Button Stop` → `I07`) nhưng **không xuất hiện** trong chương trình |

> 📌 Nhiều khả năng bảng I/O ghi nhầm `X21` thành `X23`. Cần mở GX Works2 đối chiếu, hoặc đo trực tiếp xem cảm biến cuối băng tải đấu vào chân nào.

---

**Xem tiếp:** [04 — Trình tự vận hành & khóa liên động](04-sequence-and-interlocks.md) · [07 — Chương trình PLC (Ladder)](07-plc-ladder.md)
