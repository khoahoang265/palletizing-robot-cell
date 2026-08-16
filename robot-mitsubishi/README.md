# Robot Mitsubishi MELFA RV-4FR-R-SH — Palletizing nhiều lớp

## Nội dung thư mục

| File | Mô tả |
|------|-------|
| `palletizing_multilayer.prg` | ✅ **Chương trình thật** — MELFA BASIC IV, xếp 3 lớp × ma trận 3×3 |

## 1. Thông số robot

| Mục | Giá trị |
|-----|---------|
| Model | **Mitsubishi MELFA RV-4FR-R-SH** |
| Số bậc tự do | 6 |
| Tải trọng | 4 kg |
| Tool | Giác hút chân không |
| Ngôn ngữ | **MELFA BASIC IV** |
| Phần mềm | RT ToolBox2 / RT ToolBox3 |

## 2. Bài toán thực tế

Chương trình xếp **3 lớp**, mỗi lớp là ma trận **3×3** — tổng **27 sản phẩm** trên một pallet.

```
        Lớp 3  (Z = +60 mm)   ┌───┬───┬───┐
                              │ 1 │ 2 │ 3 │
        Lớp 2  (Z = +30 mm)   ├───┼───┼───┤
                              │ 4 │ 5 │ 6 │
        Lớp 1  (Z =   0 mm)   ├───┼───┼───┤
                              │ 7 │ 8 │ 9 │
                              └───┴───┴───┘
        3 lớp × 9 vị trí = 27 sản phẩm
```

## 3. Bảng tham số — điểm mạnh nhất của chương trình

Toàn bộ tham số được gom lên đầu chương trình dưới dạng biến. Đổi kích thước pallet, số lớp hay tốc độ chỉ cần sửa **một dòng**, không phải lần mò trong thân chương trình:

| Biến | Giá trị | Ý nghĩa | Đổi khi nào |
|------|---------|---------|-------------|
| `M1` | `3` | Số cột | Đổi kích thước pallet |
| `M2` | `3` | Số hàng | Đổi kích thước pallet |
| `M3` | `50.0` | Khoảng cách tiếp cận (mm) | Sản phẩm cao hơn / thấp hơn |
| `M4` | `50` | Tốc độ di chuyển (%) | Tăng nhịp sản xuất |
| `M5` | `20` | Tốc độ tiếp cận (%) | Sản phẩm dễ xê dịch |
| `M6` | `1` | Bộ đếm sản phẩm trong 1 lớp | (biến chạy) |
| `M7` | `0` | Bộ đếm lớp | (biến chạy) |
| `M8` | `3` | **Tổng số lớp** | Đổi chiều cao chồng |
| `M9` | `30.0` | **Chiều cao mỗi lớp** (mm) | Đổi loại sản phẩm |

> 💡 Đây là cách viết chương trình đúng chuẩn công nghiệp. Người vận hành đổi loại sản phẩm chỉ cần sửa `M9`, đổi số lớp chỉ cần sửa `M8` — không cần hiểu phần còn lại của chương trình.

## 4. Cấu trúc chương trình

```mermaid
flowchart TB
    INIT["*INIT<br/>Servo ON · HClose · MOV P1"]
    DEFPLT["DEF PLT 1<br/>Định nghĩa pallet 3x3"]
    LAYER["*LAYER_LOOP<br/>M6 = 1 (reset đếm trong lớp)"]
    LOOP["*LOOP"]
    PICK["GOSUB *PICK<br/>Gắp tại P2"]
    CALC["P10 = PLT 1, M6<br/>P10.Z += M9 x M7"]
    PLACE["GOSUB *PLACE<br/>Đặt tại P10"]
    C1{"M6 &lt;= 9 ?"}
    C2{"M7 &lt; 3 ?"}
    DONE["MOV P1 · HLT · END"]

    INIT --> DEFPLT --> LAYER --> LOOP --> PICK --> CALC --> PLACE --> C1
    C1 -->|"Còn vị trí"| LOOP
    C1 -->|"Hết lớp"| C2
    C2 -->|"Còn lớp"| LAYER
    C2 -->|"Xong hết"| DONE
```

Hai vòng lặp lồng nhau: vòng ngoài đếm **lớp** (`M7`), vòng trong đếm **vị trí trong lớp** (`M6`).

## 5. Thuật toán nâng lớp

```basic
P10 = PLT 1, M6                  ' toạ độ vị trí thứ M6 trong ma trận 3x3
P10.Z = P10.Z + (M9 * M7)        ' cộng thêm chiều cao lớp
```

Chỉ **hai dòng** để xử lý xếp chồng nhiều lớp. `DEF PLT` chỉ định nghĩa **một lớp phẳng**; việc nâng độ cao được xử lý riêng bằng cách cộng vào toạ độ `Z`.

| Lớp | `M7` | Z cộng thêm |
|:---:|:----:|:-----------:|
| 1 | 0 | 0 mm |
| 2 | 1 | 30 mm |
| 3 | 2 | 60 mm |

Ưu điểm: không phải dạy lại 4 điểm góc cho từng lớp — vẫn chỉ cần **6 điểm** cho toàn bộ 27 vị trí.

## 6. Lệnh `HOpen` = GẮP, `HClose` = NHẢ — tên gọi bị đảo

Đây là chi tiết dễ gây nhầm lẫn nhất khi đọc chương trình:

```basic
*PICK
  MVS P2
  HOpen 1        ' <-- tại vị trí GẮP  => HOpen = HÚT/KẸP
  DLY 0.5

*PLACE
  MVS P10
  HClose 1       ' <-- tại vị trí ĐẶT  => HClose = NHẢ
  DLY 0.3
```

`HOpen` / `HClose` trên MELFA điều khiển **cặp ngõ ra van khí nén**, không phải trạng thái vật lý của tool. Tuỳ cách đấu van mà "Open" có thể là bật chân không. Ở hệ thống này, đấu nối làm cho:

| Lệnh | Ngõ ra van | Tác dụng thực tế |
|------|-----------|------------------|
| `HOpen 1` | Van 1 phía A | **Bật chân không — hút sản phẩm** |
| `HClose 1` | Van 1 phía B | **Tắt chân không — nhả sản phẩm** |

Ở `*INIT` chương trình gọi `HClose 1` — tức khởi động ở trạng thái **nhả**, đúng và an toàn.

> 📌 Khi bàn giao hoặc sửa chương trình, cần ghi rõ điều này. Người khác đọc `HOpen` ở đoạn PICK rất dễ tưởng là "mở tay gắp" và sửa nhầm thành `HClose`.

## 7. Chiến lược tốc độ

```basic
OVRD M4      ' 50% - di chuyển tự do
  MOV P1
  MOV P2, -M3
OVRD M5      ' 20% - tiếp cận
  MVS P2
```

| Giai đoạn | Override | Lệnh | Lý do |
|-----------|:--------:|------|-------|
| Di chuyển tự do | 50 % | `MOV` (khớp) | Không gian trống, ưu tiên tốc độ |
| Tiếp cận / rút ra | 20 % | `MVS` (đường thẳng) | Gần sản phẩm, cần chính xác và không rung |

Cùng nguyên tắc với chương trình Nachi: **nhanh khi bay, chậm khi chạm**.

## 8. Ba nhận xét kỹ thuật

### 8.1 Luôn đi qua `P1` giữa các thao tác — ✅ tốt

```basic
*PICK
  MOV P1          ' về điểm an toàn trước
  MOV P2, -M3
```

Cả `*PICK` và `*PLACE` đều đi qua `P1` (Home) trước. Đây là cách viết **an toàn**: mọi đường đi giữa hai vùng đều qua một điểm đã biết chắc không va chạm, thay vì để robot tự nội suy đường thẳng từ pallet sang băng tải.

**Đánh đổi:** chu kỳ dài hơn. Nếu cần tăng nhịp, có thể bỏ `MOV P1` trong `*PLACE` — nhưng phải mô phỏng kỹ đường đi trực tiếp từ `P2` sang vùng pallet.

### 8.2 Chưa có bắt tay tín hiệu với PLC

Chương trình **không có lệnh `Wait M_In(...)`** trước khi gắp. Robot chạy vòng lặp tự do, không kiểm tra xem đã có sản phẩm tại `P2` hay chưa.

Điều này khác với **interlock #3** trong đặc tả (*“Robot pallet không gắp nếu chưa có sản phẩm tại vị trí pick”*). Hiện tại điều kiện đó phụ thuộc vào **canh thời gian**, không phải tín hiệu.

**Đề xuất bổ sung** — thêm 1 dòng đầu `*PICK`:

```basic
*PICK
  Wait M_In(6) = 1        ' <-- chờ PLC báo có sản phẩm tại vị trí gắp
  OVRD M4
  MOV P1
  ...
```

và 1 dòng cuối `*PLACE` để báo PLC đã xong:

```basic
  M_Out(12) = 1
  Dly 0.2
  M_Out(12) = 0
```

Cách này đưa robot Mitsubishi về cùng mô hình bắt tay như robot Nachi (đã có `WAIT I[I10]` / `SET[O13]`), giúp hệ thống chịu được thay đổi nhịp mà không cần chỉnh lại thời gian.

### 8.3 Lệnh `HLT` cuối chương trình cần thao tác tay để chạy tiếp

```basic
  MOV P1
  M6 = 1
  M7 = 0
  HLT
  END
```

Sau khi xếp đủ 27 sản phẩm, `HLT` dừng chương trình — cần người vận hành nhấn Start lại sau khi thay pallet. Điều này **hợp lý** vì bắt buộc phải có người thay pallet.

Nếu muốn tự động hoá thêm, có thể thay bằng tín hiệu chờ thay pallet:

```basic
  M_Out(11) = 1           ' báo PLC: pallet đầy
  Wait M_In(7) = 1        ' chờ xác nhận đã thay pallet
  M_Out(11) = 0
  GoTo *INIT
```

## 9. Sáu điểm cần dạy

| Điểm | Vai trò | Ghi chú khi dạy |
|------|---------|-----------------|
| `P1` | Vị trí an toàn (Home) | Ngoài vùng băng tải, không cản robot Nachi |
| `P2` | Vị trí gắp (cố định) | Đúng vị trí cảm biến `X23` dừng sản phẩm |
| `P3` | Góc pallet thứ 1 (Start) | Vị trí số 1 của lớp dưới cùng |
| `P4` | Cuối hàng A (góc 2) | |
| `P5` | Cuối hàng B (góc 3) | |
| `P6` | Góc chéo (góc 4) | |

**Quan trọng:** dạy `P3`…`P6` ở **lớp dưới cùng** (`M7 = 0`). Các lớp trên được tính tự động bằng `P10.Z + M9 * M7`.

## 10. Lệnh `DEF PLT` trong chương trình thật

```basic
DEF PLT 1, P3, P4, P5, P6, M1, M2, 1
```

| Tham số | Giá trị | Ý nghĩa |
|---------|---------|---------|
| Số pallet | `1` | Định danh pallet |
| Điểm bắt đầu | `P3` | Góc thứ 1 |
| Điểm cuối A | `P4` | Góc thứ 2 |
| Điểm cuối B | `P5` | Góc thứ 3 |
| Điểm chéo | `P6` | Góc thứ 4 |
| Số lượng A | `M1` = 3 | 3 cột |
| Số lượng B | `M2` = 3 | 3 hàng |
| **Kiểu xếp** | **`1`** | Kiểu xếp đang dùng trong hệ thống thật |

Lấy toạ độ vị trí thứ `M6` (cú pháp MELFA BASIC IV, không dùng ngoặc đơn):

```basic
P10 = PLT 1, M6
```

> 📌 Trên MELFA BASIC V cú pháp là `P10 = (Plt 1, M6)` — có ngoặc đơn. Đây là khác biệt cần lưu ý nếu chuyển chương trình sang controller đời mới.

## 11. Xử lý sự cố thường gặp

| Hiện tượng | Nguyên nhân có thể | Cách kiểm tra |
|------------|--------------------|---------------|
| Sản phẩm rơi giữa đường | `DLY 0.5` sau `HOpen 1` chưa đủ, hoặc rò khí | Tăng `DLY` lên 0.8, kiểm tra đầu giác hút |
| Lớp 2, lớp 3 đặt quá cao / quá thấp | `M9` không khớp chiều cao thật của sản phẩm | Đo lại chiều cao sản phẩm, sửa `M9` |
| Vị trí xếp lệch dần về một góc | `P3`…`P6` không cùng độ cao Z hoặc lệch tâm | Dạy lại 4 điểm góc, kiểm tra bằng Simulation |
| Thứ tự xếp không như mong muốn | Tham số *kiểu xếp* của `DEF PLT` | Thử đổi giữa `1` / `2`, mô phỏng lại |
| Robot gắp hụt (không có sản phẩm) | Chưa có `Wait M_In` — xem mục 8.2 | Bổ sung bắt tay tín hiệu với PLC |
| Robot dừng sau 27 sản phẩm | `HLT` — đúng thiết kế, chờ thay pallet | Nhấn Start lại sau khi thay pallet |

---

**Xem thêm:** [Thuật toán xếp pallet](../docs/06-palletizing-pattern.md) · [Trình tự & interlock](../docs/04-sequence-and-interlocks.md) · [Chương trình Nachi](../robot-nachi/README.md)
