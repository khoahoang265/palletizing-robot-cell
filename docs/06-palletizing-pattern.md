# 06 — Thuật toán xếp pallet ma trận 3×3, nhiều lớp

## 1. Bố trí pallet

Pallet gồm **9 vị trí** trên một lớp, xếp theo thứ tự từ trái sang phải, từ hàng trên xuống hàng dưới:

```
        ┌─────┬─────┬─────┐
        │  1  │  2  │  3  │   ← Hàng 1
        ├─────┼─────┼─────┤
        │  4  │  5  │  6  │   ← Hàng 2
        ├─────┼─────┼─────┤
        │  7  │  8  │  9  │   ← Hàng 3
        └─────┴─────┴─────┘
          Cột1  Cột2  Cột3
```

## 2. Bốn điểm góc cần dạy

Thay vì dạy cả 9 điểm (mất thời gian và sai số tích lũy), chỉ cần dạy **4 điểm góc** — robot nội suy tuyến tính ra 9 vị trí.

```
   P3 ●─────────────────● P4
      │                 │
      │   Pallet 3x3    │
      │                 │
   P5 ●─────────────────● P6
```

| Điểm | Vị trí | Vai trò |
|------|--------|---------|
| `P3` | Góc trên-trái | **Điểm bắt đầu** (start point) — tương ứng vị trí số 1 |
| `P4` | Góc trên-phải | Điểm cuối trục A — tương ứng vị trí số 3 |
| `P5` | Góc dưới-trái | Điểm cuối trục B — tương ứng vị trí số 7 |
| `P6` | Góc dưới-phải | **Điểm chéo** (diagonal point) — tương ứng vị trí số 9 |

> 📌 Tên biến `P3`…`P6` lấy theo đúng chương trình thật đang chạy trên robot (`P1` = Home, `P2` = vị trí gắp).

> 💡 **Vì sao cần cả 4 điểm mà không phải 3?** Điểm chéo `P6` cho phép robot bù sai lệch nếu pallet đặt không hoàn toàn vuông góc hoặc bề mặt hơi nghiêng. Với 3 điểm, robot buộc phải giả định pallet là hình bình hành hoàn hảo.

## 3. Công thức tính vị trí thứ n

Với `n` chạy từ 1 đến 9:

```
row = ((n - 1) ÷ 3) + 1        (÷ là phép chia lấy phần nguyên)
col = ((n - 1) mod 3) + 1
```

Bảng tra:

| n | row | col | Vị trí trên pallet |
|:-:|:---:|:---:|-------------------|
| 1 | 1 | 1 | Trên-trái (= `P3`) |
| 2 | 1 | 2 | Trên-giữa |
| 3 | 1 | 3 | Trên-phải (= `P4`) |
| 4 | 2 | 1 | Giữa-trái |
| 5 | 2 | 2 | Chính giữa |
| 6 | 2 | 3 | Giữa-phải |
| 7 | 3 | 1 | Dưới-trái (= `P5`) |
| 8 | 3 | 2 | Dưới-giữa |
| 9 | 3 | 3 | Dưới-phải (= `P6`) |

Tọa độ nội suy tuyến tính:

```
u = (col - 1) / (3 - 1)        →  u ∈ {0 , 0.5 , 1}
v = (row - 1) / (3 - 1)        →  v ∈ {0 , 0.5 , 1}

P(n) = P3 + u·(P4 - P3) + v·(P5 - P3) + u·v·(P6 - P4 - P5 + P3)
```

Số hạng cuối `u·v·(P6 - P4 - P5 + P3)` chính là phần bù sai lệch hình học khi pallet không phải hình bình hành hoàn hảo. Nếu pallet vuông vắn tuyệt đối thì `P6 = P4 + P5 - P3` và số hạng này bằng 0.

## 4. Triển khai thực tế trên MELFA BASIC IV

Mitsubishi tích hợp sẵn phép nội suy trên bằng cặp lệnh `DEF PLT` / `PLT`. Trích từ chương trình đang chạy trên robot RV-4FR-R-SH:

```basic
' Định nghĩa pallet số 1 từ 4 điểm góc đã dạy
  DEF PLT 1, P3, P4, P5, P6, M1, M2, 1

' Lấy tọa độ vị trí thứ M6 (1…9)
  P10 = PLT 1, M6
```

**Cú pháp `DEF PLT`:**

```
DEF PLT <số pallet>, <điểm bắt đầu>, <điểm cuối A>, <điểm cuối B>, <điểm chéo>,
        <số lượng A>, <số lượng B>, <kiểu xếp>
```

| Tham số | Giá trị thật | Ý nghĩa |
|---------|--------------|---------|
| Số pallet | `1` | Định danh pallet (controller hỗ trợ nhiều pallet cùng lúc) |
| Điểm bắt đầu | `P3` | Góc pallet thứ 1 |
| Điểm cuối A | `P4` | Cuối hàng A — góc thứ 2 |
| Điểm cuối B | `P5` | Cuối hàng B — góc thứ 3 |
| Điểm chéo | `P6` | Góc chéo — góc thứ 4 |
| Số lượng A | `M1` = 3 | 3 vị trí theo hướng `P3 → P4` |
| Số lượng B | `M2` = 3 | 3 vị trí theo hướng `P3 → P5` |
| Kiểu xếp | **`1`** | Giá trị đang dùng trong hệ thống thật |

> 📌 **Khác biệt cú pháp giữa hai phiên bản:** MELFA BASIC IV viết `P10 = PLT 1, M6` (không ngoặc đơn), MELFA BASIC V viết `P10 = (Plt 1, M6)` (có ngoặc đơn). Cần lưu ý nếu chuyển chương trình sang controller đời mới.

## 5. Xếp nhiều lớp — cách hệ thống thật đang làm

Hệ thống thực tế xếp **3 lớp**, mỗi lớp là ma trận 3×3 → tổng **27 sản phẩm**.

```
        Lớp 3  (Z = +60 mm)   ┌───┬───┬───┐
                              │ 1 │ 2 │ 3 │
        Lớp 2  (Z = +30 mm)   ├───┼───┼───┤
                              │ 4 │ 5 │ 6 │
        Lớp 1  (Z =   0 mm)   ├───┼───┼───┤
                              │ 7 │ 8 │ 9 │
                              └───┴───┴───┘
```

`DEF PLT` chỉ định nghĩa **một lớp phẳng**. Việc nâng độ cao được xử lý riêng bằng cách cộng vào toạ độ `Z` — chỉ **hai dòng**:

```basic
  P10 = PLT 1, M6                  ' toạ độ vị trí thứ M6 trong lớp
  P10.Z = P10.Z + (M9 * M7)        ' M9 = chiều cao lớp, M7 = số lớp đã xong
```

| Lớp | `M7` | Z cộng thêm |
|:---:|:----:|:-----------:|
| 1 | 0 | 0 mm |
| 2 | 1 | 30 mm |
| 3 | 2 | 60 mm |

**Ưu điểm:** vẫn chỉ cần dạy **4 điểm góc ở lớp dưới cùng** cho toàn bộ 27 vị trí — không phải dạy lại cho từng lớp.

## 6. Hai vòng lặp lồng nhau

```basic
*LAYER_LOOP
  M6 = 1                       ' reset bộ đếm vị trí mỗi khi sang lớp mới
*LOOP
  GOSUB *PICK
  P10 = PLT 1, M6
  P10.Z = P10.Z + (M9 * M7)
  GOSUB *PLACE
  M6 = M6 + 1
  IF M6 <= (M1 * M2) THEN *LOOP        ' còn vị trí trong lớp → lặp trong
  M7 = M7 + 1
  IF M7 < M8 THEN *LAYER_LOOP          ' còn lớp → lặp ngoài
```

| Vòng | Biến đếm | Điều kiện thoát |
|------|----------|-----------------|
| Trong — vị trí trong lớp | `M6` (1…9) | `M6 > M1 × M2` |
| Ngoài — lớp | `M7` (0…2) | `M7 >= M8` |

**Điểm mấu chốt:** `M6 = 1` phải nằm **trong** `*LAYER_LOOP` (không phải trước nó), nếu không bộ đếm vị trí sẽ không reset khi sang lớp mới.

Chương trình đầy đủ: [`../robot-mitsubishi/palletizing_multilayer.prg`](../robot-mitsubishi/palletizing_multilayer.prg)

## 7. Lưu ý khi dạy điểm

| Lưu ý | Lý do |
|-------|-------|
| Dạy 4 điểm góc ở **cùng độ cao Z** | Nếu lệch Z, sản phẩm ở góc này bị đè, góc kia bị thả rơi từ trên cao |
| Dạy tại **tâm sản phẩm**, không phải mép | Nội suy tính theo tâm; dạy lệch mép sẽ tích lũy sai số về phía góc đối diện |
| Giữ nguyên **hướng tool (orientation)** giữa 4 điểm | Nếu hướng khác nhau, robot sẽ xoay cổ tay giữa các vị trí — dễ va chạm và chậm chu kỳ |
| Luôn có điểm **approach** cách bề mặt 30–50 mm | Robot đi xuống thẳng đứng vào vị trí đặt, tránh quét ngang qua sản phẩm đã xếp |
| Kiểm tra khoảng cách giữa các vị trí ≥ đường kính sản phẩm + 2–3 mm | Đặt quá sát sẽ va chạm khi giác hút hạ xuống |
| Dạy 4 điểm góc ở **lớp dưới cùng** (`M7 = 0`) | Các lớp trên được tính tự động bằng `P10.Z + M9 × M7` — dạy ở lớp trên sẽ làm toàn bộ pallet lệch lên |
| Đo đúng chiều cao sản phẩm để đặt `M9` | `M9` sai 1 mm → lớp 3 lệch 2 mm; sai 3 mm → lớp 3 lệch 6 mm, đủ để sản phẩm đổ |

---

**Xem tiếp:** [07 — Chương trình PLC (Ladder)](07-plc-ladder.md)
