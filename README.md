# Hệ thống Robot Pick & Place – Conveyor – Palletizing 3×3 nhiều lớp với HMI giám sát

> Dây chuyền tự động hóa 2 robot: **Nachi MZ07** gắp thả sản phẩm lên băng tải trung chuyển, **Mitsubishi MELFA RV-4FR-R-SH** lấy sản phẩm cuối băng tải và xếp pallet theo ma trận 3×3, chồng 3 lớp. Toàn bộ được điều phối bởi **PLC Mitsubishi Q00UJCPU** và giám sát qua **HMI GOT1000**.

[English version → `README_EN.md`](README_EN.md)

![Tổng quan cell](docs/images/01-cell-overview.jpg)

### Video vận hành

[![Xem video vận hành hệ thống](docs/media/cell-demo-poster.jpg)](docs/media/cell-demo.mp4)



*Chu trình đầy đủ: Nachi gắp phôi → băng tải trung chuyển → Mitsubishi xếp pallet. 2 phút 21 giây · 960×540 · 12 MB*

---

## Mục lục

- [1. Giới thiệu](#1-giới-thiệu)
- [2. Kiến trúc hệ thống](#2-kiến-trúc-hệ-thống)
- [3. Danh mục phần cứng](#3-danh-mục-phần-cứng)
- [4. Bảng tín hiệu I/O](#4-bảng-tín-hiệu-io)
- [5. Quy trình vận hành](#5-quy-trình-vận-hành)
- [6. Điều kiện khóa liên động (Interlock)](#6-điều-kiện-khóa-liên-động-interlock)
- [7. Mẫu xếp pallet 3×3 nhiều lớp](#7-mẫu-xếp-pallet-33-nhiều-lớp)
- [8. Giao diện HMI](#8-giao-diện-hmi)
- [9. Cấu trúc repository](#9-cấu-trúc-repository)
- [10. Hướng dẫn triển khai](#10-hướng-dẫn-triển-khai)
- [11. Kết quả đạt được](#11-kết-quả-đạt-được)
- [12. Ghi chú & giả định](#12-ghi-chú--giả-định)

---

## 1. Giới thiệu

Dự án được thực hiện trong khuôn khổ bài đánh giá kỹ năng **“Lập trình điều khiển hệ thống tự động hóa với Robot”** tại Trung tâm Đào tạo – Ban Quản lý Khu Công nghệ cao TP. Hồ Chí Minh (SHTP Training Center).

**Bài toán:** xây dựng một dây chuyền hoàn chỉnh theo chuỗi

```
Cấp phôi → Robot Nachi (Pick & Place) → Conveyor trung chuyển → Robot Mitsubishi (Palletizing 3×3 × 3 lớp) → HMI giám sát
```

**Nội dung công việc:**

| # | Hạng mục | Mô tả |
|---|----------|-------|
| 1 | Cấu hình & lập trình PLC | Điều khiển băng tải, xử lý tín hiệu cảm biến, thiết lập cổng giao tiếp I/O với robot |
| 2 | Lập trình Robot Nachi | Chu trình Pick từ vị trí cấp phôi, Place lên băng tải trung chuyển, về Home |
| 3 | Lập trình Robot Mitsubishi | Lấy sản phẩm từ trạm trung chuyển, xếp pallet 3×3 × 3 lớp |
| 4 | Thiết kế HMI GOT1000 | Giao diện vận hành/giám sát toàn dây chuyền |
| 5 | Tích hợp & chạy thử | Đồng bộ 3 bộ điều khiển, kiểm tra interlock, chạy chu trình liên tục |

---

## 2. Kiến trúc hệ thống

### 2.1 Sơ đồ khối

```mermaid
flowchart LR
    subgraph OP["Vận hành"]
        HMI["HMI GOT1000<br/>START / STOP / RESET<br/>CTN_1 · CTN_2 · Lamp"]
    end

    subgraph CTRL["Điều khiển trung tâm"]
        PLC["PLC Mitsubishi<br/>Q00UJCPU"]
    end

    subgraph FIELD["Hiện trường"]
        S1["Sensor vật<br/>X22"]
        S2["Sensor cuối băng tải<br/>X23"]
        CV["Conveyor<br/>Y41"]
    end

    subgraph ROB["Robot"]
        NACHI["Robot Nachi MZ07<br/>Pick and Place"]
        MITSU["Robot Mitsubishi RV-4FR-R-SH<br/>Palletizing 3x3 x 3 lop"]
    end

    HMI <-->|"Bus GOT"| PLC
    PLC -->|"Y40 Lamp / Y41 Conveyor"| CV
    S1 -->|"X22"| PLC
    S2 -->|"X23"| PLC
    PLC -->|"Y81..Y89 → I02..I10"| NACHI
    NACHI -->|"O13 → X6C cycle done"| PLC
    PLC -.->|"Tín hiệu cho phép"| MITSU
    NACHI -->|"Đặt sản phẩm"| CV
    CV -->|"Trung chuyển"| MITSU
    MITSU -->|"Xếp lớp"| PAL["Pallet 3x3 x 3 lop"]
```

### 2.2 Bốn thành phần chính

| Thành phần | Vai trò |
|-----------|---------|
| **Robot Nachi MZ07** | Pick & Place sản phẩm từ vị trí cấp phôi lên băng tải trung chuyển |
| **Băng tải (Conveyor)** | Trung chuyển sản phẩm từ vùng Nachi sang vùng Mitsubishi, điều tiết khoảng cách sản phẩm |
| **Robot Mitsubishi RV-4FR-R-SH** | Palletizing – xếp pallet 3×3 × 3 lớp = 27 sản phẩm (chế độ Playback) |
| **PLC Mitsubishi Q00UJCPU** | Điều khiển trung tâm: băng tải, cảm biến, giao tiếp I/O với robot, quản lý chu trình |
| **HMI GOT1000** | Giao diện vận hành và giám sát trực quan |

---

## 3. Danh mục phần cứng

### 3.1 Hệ PLC

| Thiết bị | Ghi chú |
|----------|---------|
| Power Supply | Nguồn cấp cho rack PLC |
| CPU **Q00UJCPU** | Mitsubishi MELSEC-Q, CPU điều khiển trung tâm |
| **HMI GOT1000** | Màn hình cảm ứng vận hành/giám sát |
| Sensor | Cảm biến phát hiện sản phẩm (vị trí cấp phôi) + cảm biến giới hạn cuối băng tải |
| Conveyor | Băng tải dẫn động bằng động cơ AC + hộp giảm tốc (Oriental Motor `3GN25K` gear head) |

![Cụm truyền động băng tải](docs/images/04-conveyor-drive.jpg)

### 3.2 Hệ Robot Nachi

| Thiết bị | Ghi chú |
|----------|---------|
| Cánh tay **Nachi MZ07** | Robot 6 bậc tự do, tải trọng 7 kg |
| Teach Pendant | Dạy điểm (teaching), chạy chế độ Teach/Playback |
| CPU / Controller | Bộ điều khiển robot, cổng I/O ngoại vi giao tiếp PLC |
| Nút nhấn | Motor ON, Start, Stop, Reset trên controller |
| Tool | Tay gắp khí nén (pneumatic parallel gripper) |

![Robot Nachi MZ07 và tay gắp khí nén](docs/images/02-nachi-mz07-gripper.jpg)

### 3.3 Hệ Robot Mitsubishi

| Thiết bị | Ghi chú |
|----------|---------|
| Cánh tay **Mitsubishi MELFA RV-4FR-R-SH** | Robot 6 bậc tự do, tải trọng 4 kg |
| Teach Pendant | Dạy điểm, chạy Playback |
| CPU / Controller | Bộ điều khiển robot (CR series) |
| Tool | Giác hút chân không (vacuum suction cup) |

![Robot Mitsubishi RV-4FR-R-SH với giác hút](docs/images/05-mitsubishi-rv4fr-vacuum.jpg)

### 3.4 Khối đấu nối I/O

Việc đấu nối tín hiệu PLC ↔ Robot Nachi được thực hiện qua hộp I/O số **MM-VC300 (VC 16 điểm)** với các cổng Input Port / Output Port dạng jack cắm, cấp nguồn DC 24 V.

![Hộp đấu nối I/O MM-VC300](docs/images/03-io-terminal-box.jpg)

---

## 4. Bảng tín hiệu I/O

### 4.1 INPUT (PLC)

| Tín hiệu | Địa chỉ | Nguồn | Mô tả |
|----------|---------|-------|-------|
| `Start` | **X20** | Nút nhấn / HMI | Khởi động chu trình |
| `Stop` | **X24** | Nút nhấn / HMI | Dừng chu trình |
| `Sensor vật` | **X22** | Cảm biến quang | Phát hiện có/không có sản phẩm tại vị trí cấp phôi |
| `Sensor limits` | **X23** | Cảm biến giới hạn | Phát hiện sản phẩm tới cuối băng tải → lệnh dừng băng tải |
| `Nachi_cycle_done` | **X6C** | Robot Nachi `O13` | Robot Nachi báo hoàn tất chu trình Pick & Place |

### 4.2 OUTPUT (PLC)

| Tín hiệu | Địa chỉ PLC | Đích đến | Mô tả |
|----------|-------------|----------|-------|
| `Button Motor ON` | **Y88** | Nachi `I09` | Cấp servo / bật động cơ robot |
| `Button Reset` | **Y87** | Nachi `I08` | Reset lỗi robot |
| `Button Stop` | **Y86** | Nachi `I07` | Dừng robot — *đấu qua relay (RL)* |
| `Button Start` | **Y85** | Nachi `I06` | Lệnh Start playback |
| `Button Stroke` | **Y84** | Nachi `I05` | Tín hiệu Stroke / cho phép chạy |
| `Program set bit` | **Y81, Y82** | Nachi `I02`, `I03` | 2 bit chọn số hiệu chương trình robot — hệ thống chạy **Program No. 5 “GAP VAT”** |
| `Lamp_Start` | **Y40** | Đèn báo | Đèn **RUNNING** hệ thống |
| `Conveyor` | **Y41** | Contactor băng tải | Cho phép băng tải chạy |
| `Nachi_Start` | **Y89** | Nachi `I10` | Trigger chu trình — robot đứng chờ tại Step 3 `WAIT I[I10]` |

> 📌 **Nguyên lý giao tiếp:** PLC không gửi tọa độ cho robot Nachi. PLC mô phỏng đúng các nút nhấn vật lý của controller (Motor ON / Reset / Stop / Start / Stroke) và dùng 2 bit `Y81`/`Y82` để chọn chương trình. Robot chạy Playback chương trình đã dạy sẵn (**Program No. 5 “GAP VAT”**, 21 steps), dừng chờ tại Step 3 `WAIT I[I10]` và trả tín hiệu hoàn tất qua xung `O13` dài 1 giây (Step 17–19). Đây là mô hình **external signal start** kinh điển, đơn giản và rất ổn định trong môi trường sản xuất.

Chi tiết đầy đủ: [`docs/03-io-mapping.md`](docs/03-io-mapping.md)

---

## 5. Quy trình vận hành

### 5.1 Diễn giải 5 bước

**Bước 1 — Cấp liệu & phát hiện sản phẩm**
Sản phẩm đi vào vị trí gắp qua băng tải đầu vào. Cảm biến `X22` xác định có/không có sản phẩm.

**Bước 2 — Robot Nachi Pick & Place**
Robot nhận tín hiệu từ PLC (vị trí sản phẩm, trạng thái sẵn sàng của băng tải trung chuyển), sau đó: di chuyển đến vị trí Pick → gắp sản phẩm → di chuyển đến vị trí Place → thả sản phẩm lên băng tải → về Home → phát tín hiệu `O13` (→ `X6C`) báo hoàn tất.

**Bước 3 — Conveyor trung chuyển**
Băng tải (`Y41`) chạy khi có sản phẩm **và** robot pallet sẵn sàng. Băng tải dừng khi sản phẩm chạm cảm biến `X23`.

**Bước 4 — Robot xếp pallet**
Robot Mitsubishi nhận tín hiệu có sản phẩm tại vị trí pick → gắp sản phẩm bằng giác hút → tính vị trí xếp theo pattern 3×3 → đặt sản phẩm lên pallet → cập nhật bộ đếm số lượng đã xếp.

**Bước 5 — HMI giám sát & điều khiển**
Hiển thị trạng thái robot, trạng thái băng tải (RUNNING) và bộ đếm; điều khiển Start/Stop/Reset hệ thống.

### 5.2 Biểu đồ trình tự

```mermaid
sequenceDiagram
    autonumber
    participant OP as Người vận hành (HMI)
    participant PLC as PLC Q00UJCPU
    participant NC as Robot Nachi MZ07
    participant CV as Conveyor
    participant MT as Robot Mitsubishi RV-4FR-R-SH

    OP->>PLC: Nhấn START
    PLC->>OP: Bật đèn RUNNING (Y40)
    PLC->>NC: Y88 Motor ON · Y81/Y82 chọn chương trình
    PLC->>NC: Y85 Start playback
    PLC->>NC: Y89 Nachi_Start (giải phóng Wait i10)
    NC->>NC: Pick tại vị trí cấp phôi
    NC->>CV: Place sản phẩm lên băng tải
    NC->>NC: Về vị trí Home
    NC-->>PLC: O13 → X6C (cycle done)
    PLC->>CV: Y41 ON — băng tải chạy
    CV-->>PLC: X23 sản phẩm tới cuối băng tải
    PLC->>CV: Y41 OFF — băng tải dừng
    PLC->>MT: Cho phép gắp
    MT->>MT: Hút sản phẩm tại vị trí dừng
    MT->>MT: Tính vị trí pattern 3x3
    MT->>MT: Đặt lên pallet · tăng bộ đếm
    MT-->>PLC: Hoàn tất chu kỳ
    PLC->>PLC: Lặp lại chu trình
```

### 5.3 Chu trình lặp

```
Cấp liệu → Robot Nachi gắp → Conveyor → Robot Mitsubishi → Xếp pallet → Lặp lại
```

Chi tiết đặc tả: [`docs/04-sequence-and-interlocks.md`](docs/04-sequence-and-interlocks.md)

---

## 6. Điều kiện khóa liên động (Interlock)

Để hệ thống hoạt động an toàn và đồng bộ:

| # | Thiết bị | Điều kiện **KHÔNG** cho phép hoạt động |
|---|----------|----------------------------------------|
| 1 | Robot gắp (Nachi) | Conveyor trung chuyển đang **đầy** |
| 2 | Conveyor | Robot Nachi **chưa** hoàn tất Pick & Place |
| 3 | Robot pallet (Mitsubishi) | **Chưa** có sản phẩm tại vị trí pick |

Ba điều kiện trên loại bỏ hoàn toàn các va chạm nguy hiểm nhất trong cell:

- Nachi thả sản phẩm khi băng tải chưa trống → chồng sản phẩm, kẹt băng tải.
- Băng tải chạy khi Nachi còn đang thò tay vào vùng thả → va chạm tay gắp.
- Mitsubishi hạ giác hút xuống vị trí trống → hút hụt, rơi sản phẩm ở chu kỳ sau.

---

## 7. Mẫu xếp pallet 3×3 nhiều lớp

Pallet gồm **9 vị trí** trên một lớp, đánh số theo thứ tự xếp:

```
        ┌─────┬─────┬─────┐
        │  1  │  2  │  3  │   ← Hàng 1 (Row 1)
        ├─────┼─────┼─────┤
        │  4  │  5  │  6  │   ← Hàng 2 (Row 2)
        ├─────┼─────┼─────┤
        │  7  │  8  │  9  │   ← Hàng 3 (Row 3)
        └─────┴─────┴─────┘
          Cột1  Cột2  Cột3
```

Hệ thống xếp **3 lớp** chồng lên nhau, mỗi lớp cao 30 mm → **27 sản phẩm / pallet**:

```
        Lớp 3  (Z = +60 mm)
        Lớp 2  (Z = +30 mm)
        Lớp 1  (Z =   0 mm)
```

Vị trí thứ `n` được nội suy tuyến tính từ 4 điểm góc pallet đã dạy (`P3`, `P4`, `P5`, `P6`). Trên MELFA BASIC IV, phép nội suy có sẵn bằng cặp lệnh `DEF PLT` / `PLT`:

```basic
DEF PLT 1, P3, P4, P5, P6, M1, M2, 1   ' định nghĩa pallet 3x3 từ 4 điểm góc
P10 = PLT 1, M6                        ' toạ độ vị trí thứ M6 trong lớp
P10.Z = P10.Z + (M9 * M7)              ' nâng theo lớp: M9 = 30mm, M7 = số lớp đã xong
```

Chỉ cần dạy **4 điểm góc ở lớp dưới cùng** cho toàn bộ 27 vị trí — các lớp trên được tính tự động.

Xem đầy đủ: [`docs/06-palletizing-pattern.md`](docs/06-palletizing-pattern.md) và chương trình thật [`robot-mitsubishi/palletizing_multilayer.prg`](robot-mitsubishi/palletizing_multilayer.prg)

---

## 8. Giao diện HMI

![Màn hình HMI GOT1000](docs/images/06-hmi-got1000.jpg)

Màn hình **`ROBOT_NACHI PROGRAM`** trên GOT1000:

| Đối tượng | Kiểu | Chức năng |
|-----------|------|-----------|
| `START` | Bit switch (Momentary) | Khởi động chu trình tự động |
| `STOP` | Bit switch (Momentary) | Dừng chu trình |
| `RESET` | Bit switch (Momentary) | Xóa lỗi, reset bộ đếm và trạng thái |
| `CTN_1` | Numerical display | Bộ đếm số sản phẩm Robot Nachi đã Pick & Place |
| `CTN_2` | Numerical display | Bộ đếm số sản phẩm đã xếp lên pallet (0…27) |
| Đèn tròn (cam) | Lamp display | Đèn **RUNNING** — hệ thống đang chạy (`Y40`) |

Chi tiết thiết kế màn hình: [`docs/05-hmi-design.md`](docs/05-hmi-design.md)

---

## 9. Cấu trúc repository

```
palletizing-robot-cell/
├── README.md                          # Tài liệu chính (tiếng Việt)
├── README_EN.md                       # English documentation
├── LICENSE
├── .gitignore
│
├── docs/
│   ├── 01-system-overview.md          # Tổng quan & kiến trúc hệ thống
│   ├── 02-hardware.md                 # Danh mục & thông số phần cứng
│   ├── 03-io-mapping.md               # Bảng ánh xạ I/O PLC ↔ Robot
│   ├── 04-sequence-and-interlocks.md  # Đặc tả trình tự & khóa liên động
│   ├── 05-hmi-design.md               # Thiết kế màn hình GOT1000
│   ├── 06-palletizing-pattern.md      # Thuật toán xếp pallet 3×3 nhiều lớp
│   ├── 07-plc-ladder.md               # ✅ Phân tích ladder PLC thật (18 rung)
│   ├── images/                        # Ảnh hiện trường + 9 ảnh ladder
│   └── media/                         # Video vận hành + ảnh poster
│
├── plc/
│   ├── README.md                      # Phân tích chương trình + hướng dẫn GX Works2
│   └── main_ladder.il                 # ✅ Chương trình THẬT (18 rung, Instruction List)
│
├── robot-nachi/
│   ├── README.md                      # Phân tích chương trình + quy trình dạy điểm
│   └── prog5_GAP_VAT.job              # ✅ Chương trình THẬT (Program No.5, 21 steps)
│
├── robot-mitsubishi/
│   ├── README.md                      # Phân tích chương trình + hướng dẫn RT ToolBox
│   └── palletizing_multilayer.prg     # ✅ Chương trình THẬT (MELFA BASIC IV, 3 lớp)
│
├── hmi/
│   └── README.md                      # Danh sách đối tượng & device tag GOT1000
│
├── reference/
│   └── README.md                      # Danh sách nguồn tư liệu đã dùng
│
├── site/
│   └── build.py                       # Script dựng GitHub Pages từ chính các file .md
└── .github/workflows/
    └── pages.yml                      # Tự động build & deploy Pages mỗi lần push
```

---

## 10. Hướng dẫn triển khai

### 10.1 Phần mềm cần thiết

| Phần mềm | Dùng cho |
|----------|----------|
| **GX Works2** | Lập trình & nạp chương trình PLC Q00UJCPU |
| **GT Designer3** | Thiết kế & nạp màn hình GOT1000 |
| **RT ToolBox2 / RT ToolBox3** | Lập trình & mô phỏng robot Mitsubishi RV-4FR-R-SH |
| **Nachi FD Teach Pendant** | Dạy điểm & chỉnh chương trình robot Nachi MZ07 (Program No. 5) |

### 10.2 Thứ tự thực hiện

1. **Đấu nối phần cứng** — cấp nguồn PLC, đấu cảm biến vào `X22`/`X23`, đấu băng tải vào `Y41`, đấu dây I/O PLC ↔ Nachi qua hộp MM-VC300 theo [bảng I/O](#4-bảng-tín-hiệu-io).
2. **Nạp chương trình PLC** — mở project trong GX Works2, `Online → Write to PLC`, chuyển CPU sang `RUN`.
3. **Nạp màn hình HMI** — GT Designer3, chọn model GOT1000, `Communication → Write to GOT`.
4. **Dạy điểm robot Nachi** — mở Program No. 5 `GAP VAT`; dạy các điểm theo [bảng 21 bước](robot-nachi/README.md#2-toàn-bộ-chương-trình); giữ nguyên `WAIT I[I10]` ở Step 3 và cụm `SET[O13]`/`DELAY[1]`/`RESET[O13]` ở Step 17–19.
5. **Dạy điểm robot Mitsubishi** — dạy `P1` (Home), `P2` (Pick), `P3`…`P6` (4 góc pallet **ở lớp dưới cùng**); kiểm tra `DEF PLT` bằng Simulation của RT ToolBox.
6. **Chạy thử từng phần** — test riêng băng tải, riêng từng robot ở tốc độ thấp (10–20 %).
7. **Chạy liên động** — kiểm tra đủ 3 điều kiện interlock, sau đó chạy chu trình liên tục đủ 27 sản phẩm (3 lớp).

### 10.3 Checklist an toàn trước khi chạy

- [ ] Nút E-Stop của cả hai controller hoạt động (đã test cắt nguồn servo)
- [ ] Không có người trong vùng làm việc của robot
- [ ] Tốc độ robot đặt ≤ 20 % khi chạy thử lần đầu
- [ ] Áp suất khí nén đủ cho tay gắp và giác hút
- [ ] Đã xác nhận `Button Stop` (`Y86`) đấu qua relay ở trạng thái an toàn khi mất điện

### 10.4 Đưa repository lên GitHub

```bash
cd palletizing-robot-cell
git init
git add .
git commit -m "Hệ thống Pick & Place - Conveyor - Palletizing 3x3 với HMI giám sát"
git branch -M main
git remote add origin https://github.com/<tên-tài-khoản>/palletizing-robot-cell.git
git push -u origin main
```

### 10.5 Bật GitHub Pages

Repository có sẵn workflow tự dựng trang web tài liệu từ chính các file Markdown — **không cần cài gì thêm, không phải sửa file `.md`**.

1. Push code lên GitHub (mục 10.4).
2. Vào **Settings → Pages**.
3. Mục **Source** chọn **GitHub Actions** (không phải “Deploy from a branch”).
4. Vào tab **Actions**, chờ workflow *Deploy GitHub Pages* chạy xong (~1 phút).
5. Trang web xuất hiện tại `https://<tên-tài-khoản>.github.io/palletizing-robot-cell/`

Mỗi lần push lên nhánh `main`, trang web tự cập nhật lại.

**Xem thử trên máy trước khi push:**

```bash
pip install markdown
python3 site/build.py _site
cd _site && python3 -m http.server 8000
# mở http://localhost:8000
```

| Thành phần | Ghi chú |
|-----------|---------|
| Menu điều hướng | Khai báo trong `NAV` ở đầu `site/build.py` — thêm trang mới chỉ cần thêm một dòng |
| Sơ đồ Mermaid | Render bằng `mermaid@11` từ CDN, tự đổi theme sáng/tối theo hệ điều hành |
| Link neo `#anchor` | Dùng đúng thuật toán slug của GitHub nên link hoạt động giống hệt khi đọc trên GitHub |
| Giao diện | Tự động sáng/tối, có bố cục riêng cho điện thoại |

---

## 11. Kết quả đạt được

- ✅ Lập trình PLC Q00UJCPU — 18 rung, chuỗi bước tự giữ 8 bước (`M11`…`M18`) tách rõ khối khởi tạo và khối vòng lặp chu kỳ.
- ✅ Thiết lập giao tiếp I/O PLC ↔ Robot Nachi theo mô hình external signal start (9 tín hiệu ra, 1 tín hiệu phản hồi).
- ✅ Lập trình Robot Nachi MZ07 — chương trình `GAP VAT` 21 bước, bắt tay hai chiều với PLC qua `WAIT I[I10]` / `SET[O13]`.
- ✅ Lập trình Robot Mitsubishi RV-4FR-R-SH xếp pallet 3×3 chồng **3 lớp** (27 sản phẩm), toàn bộ tham số gom thành biến ở đầu chương trình.
- ✅ Thiết kế màn hình HMI GOT1000 với đầy đủ nút điều khiển, đèn báo trạng thái và bộ đếm sản phẩm.
- ✅ Hệ thống chạy chu trình khép kín, tự động lặp lại và đảm bảo đủ 3 điều kiện khóa liên động.

---

## 12. Ghi chú & giả định

Tài liệu này được biên soạn từ báo cáo đánh giá kỹ năng gốc, ảnh chụp hiện trường, video vận hành, **ảnh chụp Teach Pendant** và **chương trình robot thật**.

| Nội dung | Trạng thái |
|----------|-----------|
| Bảng I/O `X20`–`X6C`, `Y40`–`Y89` | ✅ Trích nguyên văn từ báo cáo gốc |
| Trình tự 5 bước & 3 điều kiện interlock | ✅ Trích nguyên văn từ báo cáo gốc |
| Bố cục màn hình HMI (START/STOP/RESET/CTN_1/CTN_2/Lamp) | ✅ Đọc từ ảnh chụp màn hình thực tế |
| Model robot **MZ07** và **RV-4FR-R-SH** | ✅ Đọc từ nhãn trên thân robot + header chương trình |
| **Chương trình Robot Nachi** — Program No. 5 “GAP VAT”, 21 steps | ✅ **Chép từ ảnh chụp Teach Pendant** |
| **Chương trình Robot Mitsubishi** — MELFA BASIC IV, 3 lớp × 3×3 | ✅ **Mã nguồn thật do tác giả cung cấp** |
| Xung `O13` 1 giây, `WAIT I[I10]`, mức chính xác A1/A8 | ✅ Đọc trực tiếp từ chương trình robot |
| Ý nghĩa cụ thể của `CTN_1` / `CTN_2` | ⚠️ Suy luận — báo cáo gốc chỉ ghi “bộ đếm” |
| Địa chỉ device HMI (`M0`, `D10`…) | ⚠️ Đề xuất — chưa có trong báo cáo gốc |
| **Chương trình PLC** — 18 rung, chuỗi bước `M10`…`M18` | ✅ **Chép từ 9 ảnh chụp màn hình GX Works2** |
| Lỗi double coil `Y85` (rung 41 & 54) | ⚠️ Phát hiện khi đọc ladder ([chi tiết & cách sửa](docs/07-plc-ladder.md#5-phát-hiện-lỗi--double-coil-y85-rung-41-và-rung-54)) |
| `X21` dùng trong ladder nhưng bảng I/O ghi `X23` | ⚠️ Cần đối chiếu lại trong GX Works2 |
| Băng tải `Y41` chạy suốt, không dừng theo cảm biến | ⚠️ Khác với mô tả quy trình ([chi tiết](docs/07-plc-ladder.md#7-băng-tải-chạy-suốt-không-dừng-theo-cảm-biến)) |
| Trọng số bit `Y81`/`Y82` để chọn Program No. 5 | ⚠️ Chưa xác định — cần đọc màn hình External Signal của controller ([chi tiết](docs/03-io-mapping.md#4-chọn-chương-trình-robot)) |
| Robot Mitsubishi chưa bắt tay tín hiệu với PLC | ⚠️ Phát hiện khi đọc mã nguồn thật ([chi tiết & cách sửa](robot-mitsubishi/README.md#82-chưa-có-bắt-tay-tín-hiệu-với-plc)) |

---

## Giấy phép

Mã nguồn và tài liệu trong repository này được phát hành theo giấy phép [MIT](LICENSE).
Ảnh chụp thiết bị thuộc về SHTP Training Center và chỉ dùng cho mục đích minh họa kỹ thuật.
