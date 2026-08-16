# 07 — Chương trình PLC (Ladder GX Works2)

> Nội dung trang này được **chép lại từ 9 ảnh chụp màn hình GX Works2** trong báo cáo gốc. Đây là chương trình thật đang chạy trên PLC Q00UJCPU, không phải bản giả định.

**Mã nguồn dạng text:** [`plc/main_ladder.il`](../plc/main_ladder.il)

---

## 1. Tổng quan

| Mục | Giá trị |
|-----|---------|
| CPU | Mitsubishi Q00UJCPU |
| Phần mềm | GX Works2 |
| Số rung | 18 |
| Dải step | 0 → 95 |
| Kiểu thiết kế | Chuỗi bước tự giữ (self-latching step sequence), 8 bước `M11`…`M18` |

## 2. Kiến trúc chương trình

Chương trình chia làm **hai khối** rõ rệt — đây là điểm thiết kế hay nhất của bài:

```mermaid
flowchart LR
    subgraph INIT["KHỐI A — Khởi tạo (chạy 1 lần)"]
        direction TB
        M11["M11 · Motor ON<br/>Y88 + T1 0.5s"]
        M12["M12 · Reset<br/>Y87 + T2 0.5s"]
        M13["M13 · Stroke<br/>Y84 + T3 0.5s"]
        M14["M14 · Start playback<br/>Y85 + T4 0.5s"]
        M11 --> M12 --> M13 --> M14
    end

    subgraph CYCLE["KHỐI B — Vòng lặp chu kỳ (lặp mỗi sản phẩm)"]
        direction TB
        M15["M15 · Trễ 2s<br/>T5 K20"]
        M16["M16 · Kích Nachi<br/>Y89"]
        M17["M17 · Chờ Nachi xong<br/>X6C · đèn Y40"]
        M18["M18 · Chờ có sản phẩm<br/>X22"]
        M15 --> M16 --> M17 --> M18
    end

    IDLE["M10 · IDLE<br/>không bước nào ON"]
    IDLE -->|"X20 Start"| M11
    M14 -->|"T4 · X21"| M15
    M18 -->|"X21"| M15
```

**Khối A** chỉ chạy một lần khi nhấn Start: đánh thức controller Nachi theo đúng trình tự nút nhấn vật lý (Motor ON → Reset → Stroke → Start playback), mỗi bước cách nhau 0,5 giây.

**Khối B** lặp lại cho từng sản phẩm: chờ 2 giây → kích `Y89` → chờ robot báo xong (`X6C`) → chờ có sản phẩm mới (`X22`) → quay lại đầu vòng.

`Rung 60` là điểm nối của hai khối: nhận đầu vào từ **cả hai phía** — `M14` khi mới khởi tạo xong, và `M18` khi quay vòng.

## 3. Bảng 18 rung

| Step | Điều kiện | Ngõ ra | Chức năng |
|:----:|-----------|--------|-----------|
| **0** | `M11/·M12/·M13/·M14/·M15/·M16/·M17/·M18/` | `M10` | Cờ **IDLE** — không bước nào đang chạy |
| **9** | `M10/` | `Y41` | **Băng tải** — chạy khi có bất kỳ bước nào hoạt động |
| **11** | `(M10·X20 + M11)·X24/·M12/` | `M11` | **Bước 1** — vào chế độ chạy |
| **17** | `M11` | `Y88`, `T1 K5` | Motor ON + đếm 0,5 s |
| **23** | `(M11·T1 + M12)·X24/·M13/` | `M12` | **Bước 2** |
| **29** | `M12` | `Y87`, `T2 K5` | Reset lỗi robot + đếm 0,5 s |
| **35** | `(M12·T2 + M13)·X24/·M14/` | `M13` | **Bước 3** |
| **41** | `M13` | `Y85`⚠️, `Y84`, `T3 K5` | Stroke + đếm 0,5 s — *xem mục 5* |
| **48** | `(M13·T3 + M14)·X24/·M15/` | `M14` | **Bước 4** |
| **54** | `M14` | `Y85`, `T4 K5` | Start playback + đếm 0,5 s |
| **60** | `((M14·T4 + M18)·X21 + M15)·X24/·M16/` | `M15` | **Bước 5** — điểm vào vòng lặp |
| **68** | `M15` | `T5 K20` | Đếm 2,0 s trước khi kích robot |
| **73** | `(M15·T5 + M16)·X24/·M17/` | `M16` | **Bước 6** |
| **79** | `M16` | `Y89` | Kích chu trình Nachi (giải phóng `WAIT I[I10]`) |
| **81** | `(M16·X6C + M17)·X24/·M18/` | `M17` | **Bước 7** — chờ robot báo hoàn tất |
| **87** | `M17` | `Y40` | Đèn báo Lamp_start |
| **89** | `(M17·X22 + M18)·X24/·M15/` | `M18` | **Bước 8** — chờ có sản phẩm, khép vòng lặp |
| **95** | `M0/` | `Y80` | Ngõ ra `Y80` (điều khiển từ HMI qua `M0`) |

Ký hiệu: `/` = tiếp điểm thường đóng (NC) · `·` = AND · `+` = OR

## 4. Ba kỹ thuật đáng học trong chương trình này

### 4.1 Bit IDLE nghịch đảo — băng tải chỉ tốn 1 rung

```
Rung 0 :  M11/ M12/ M13/ M14/ M15/ M16/ M17/ M18/  →  (M10)
Rung 9 :  M10/                                     →  (Y41)
```

Thay vì viết điều kiện băng tải cho từng bước, tác giả gom thành **một cờ IDLE**. `Y41` chỉ cần một tiếp điểm. Khi thêm bước mới, chỉ phải sửa rung 0 — rung băng tải giữ nguyên.

### 4.2 Lệnh Stop chèn vào **mọi** bước

Cả 8 rung bước đều có `ANI X24`. Nhấn Stop → toàn bộ `M11`…`M18` tắt **trong một chu kỳ quét** → `M10` lên → `Y41` tắt theo dây chuyền.

Không cần rung xử lý Stop riêng, và không có nguy cơ "quên chèn Stop vào một bước nào đó" — vì mọi bước đều được đối xử như nhau.

### 4.3 Chuỗi bước tự giữ, bước sau tắt bước trước

```
LD   M11        ; bước trước
AND  T1         ; điều kiện chuyển bước
OR   M12        ; tự giữ
ANI  X24        ; Stop
ANI  M13        ; bước SAU tắt bước NÀY
OUT  M12
```

Mẫu này lặp lại y hệt cho cả 8 bước. Ưu điểm: mỗi thời điểm chỉ một bước ON, nên chẩn đoán rất nhanh — monitor xem `M` nào đang sáng là biết ngay hệ thống đang ở đâu.

## 5. Phát hiện lỗi — double coil `Y85` (rung 41 và rung 54)

`Y85` xuất hiện làm **cuộn dây ở cả hai rung**:

```
Rung 41 :  M13  →  (Y85)  (Y84)  (T3 K5)
Rung 54 :  M14  →  (Y85)  (T4 K5)
```

PLC quét từ trên xuống, rung sau **ghi đè** rung trước trong cùng một chu kỳ quét:

| Trạng thái | Rung 41 đặt `Y85` | Rung 54 đặt `Y85` | Giá trị cuối chu kỳ quét |
|------------|:-----------------:|:-----------------:|:------------------------:|
| `M13` ON, `M14` OFF | 1 | **0** | **0** |
| `M13` OFF, `M14` ON | 0 | **1** | **1** |

→ **`Y85` ở rung 41 không bao giờ có tác dụng.** `Y85` chỉ thực sự lên trong bước `M14`.

**Kết quả cuối cùng vẫn đúng ý đồ thiết kế** (Stroke `Y84` ở bước M13, Start `Y85` ở bước M14), nên hệ thống chạy bình thường. Nhưng:

- GX Works2 sẽ báo cảnh báo **"double coil"** khi biên dịch.
- Rung 41 chứa một lệnh vô nghĩa — người bảo trì sau này đọc sẽ hiểu nhầm rằng `Y85` lên trong bước M13.
- Nếu sau này ai đó sửa rung 54, hành vi của `Y85` sẽ thay đổi theo cách khó lường.

**Khuyến nghị:** xoá `Y85` khỏi rung 41. Chương trình chạy y hệt nhưng sạch và không còn cảnh báo.

## 6. Các điểm lệch giữa bảng I/O và chương trình

| Điểm lệch | Chi tiết |
|-----------|----------|
| **`X23` khai báo nhưng không dùng** | Bảng I/O ghi `Sensor_limit: X023`, nhưng `X23` không xuất hiện ở bất kỳ rung nào |
| **`X21` dùng nhưng không khai báo** | Rung 60 dùng `X21` làm điều kiện vào vòng lặp, nhưng `X21` không có trong bảng I/O |
| **`Y80` không khai báo** | Rung 95 điều khiển `Y80` từ `M0`; cả hai đều không có trong bảng I/O |
| **`M0` không được ghi trong ladder** | Không rung nào set/reset `M0` → bit này phải đến từ HMI |

> 📌 **Nhiều khả năng bảng I/O ghi nhầm `X21` thành `X23`.** Hai địa chỉ này rất dễ nhầm khi gõ. Cần mở GX Works2 và kiểm tra lại phần khai báo, hoặc đo trực tiếp xem cảm biến cuối băng tải đấu vào chân nào.

## 7. Băng tải chạy suốt, không dừng theo cảm biến

Theo ladder, `Y41 = NOT M10` — băng tải chạy liên tục trong suốt thời gian chu trình hoạt động. **Không có rung nào cắt băng tải theo tín hiệu cảm biến.**

Điều này khác với mô tả quy trình trong báo cáo (*“Vật di chuyển đến vị trí cảm biến cuối băng tải, băng tải sẽ dừng lại”*).

Việc định vị sản phẩm hiện dựa vào **điều kiện `X21` ở rung 60** (chuỗi bước đứng chờ) chứ không phải dừng băng tải. Nếu muốn đúng như mô tả, cần thêm điều kiện vào rung 9:

```
LDI  M10
ANI  X21        ; hoặc X23 — cảm biến cuối băng tải
OUT  Y41
```

## 8. Bảng timer

| Timer | Giá trị | Thời gian | Dùng ở bước | Mục đích |
|:-----:|:-------:|:---------:|:-----------:|----------|
| `T1` | `K5` | 0,5 s | M11 | Giữ Motor ON đủ lâu để controller nhận |
| `T2` | `K5` | 0,5 s | M12 | Giữ xung Reset |
| `T3` | `K5` | 0,5 s | M13 | Giữ tín hiệu Stroke |
| `T4` | `K5` | 0,5 s | M14 | Giữ xung Start playback |
| `T5` | `K20` | **2,0 s** | M15 | Trễ trước mỗi chu kỳ robot |

`T5` dài gấp 4 lần các timer khác — đây là **thời gian đệm giữa các chu kỳ**, cho robot Mitsubishi kịp lấy sản phẩm trước khi Nachi thả sản phẩm tiếp theo. Đây chính là chỗ chỉnh nhịp sản xuất của cả dây chuyền.

## 9. Ảnh chụp màn hình gốc

### Rung 0 – 11
![Ladder 1](images/plc/ladder-01.png)

### Rung 17 – 23
![Ladder 2](images/plc/ladder-02.png)

### Rung 29 – 35
![Ladder 3](images/plc/ladder-03.png)

### Rung 41 – 48
![Ladder 4](images/plc/ladder-04.png)

### Rung 48 – 54
![Ladder 5](images/plc/ladder-05.png)

### Rung 60 – 68
![Ladder 6](images/plc/ladder-06.png)

### Rung 68 – 79
![Ladder 7](images/plc/ladder-07.png)

### Rung 79 – 87
![Ladder 8](images/plc/ladder-08.png)

### Rung 87 – 95
![Ladder 9](images/plc/ladder-09.png)

---

**Xem thêm:** [Bảng ánh xạ I/O](03-io-mapping.md) · [Trình tự & interlock](04-sequence-and-interlocks.md) · [Chương trình Nachi](../robot-nachi/README.md)
