# 01 — Tổng quan & kiến trúc hệ thống

## 1. Bài toán

Xây dựng dây chuyền tự động hóa hoàn chỉnh gồm hai robot phối hợp qua một băng tải trung chuyển, điều phối tập trung bằng PLC và giám sát qua HMI:

```
Cấp phôi → Robot Nachi (Pick & Place) → Conveyor trung chuyển → Robot Mitsubishi (Palletizing 3×3) → HMI giám sát
```

## 2. Phân vùng chức năng

Hệ thống được chia thành 3 vùng chức năng rõ rệt. Đây là cách phân vùng quan trọng vì nó quyết định ranh giới trách nhiệm của từng bộ điều khiển.

| Vùng | Thiết bị | Bộ điều khiển chịu trách nhiệm |
|------|----------|-------------------------------|
| **Vùng cấp phôi** | Vị trí cấp phôi, cảm biến vật `X22`, Robot Nachi MZ07 | PLC ra lệnh — Robot Nachi tự thực thi quỹ đạo |
| **Vùng trung chuyển** | Băng tải, cảm biến giới hạn `X23` | PLC điều khiển trực tiếp |
| **Vùng xếp pallet** | Robot Mitsubishi RV-4FR-R-SH, pallet 3×3 × 3 lớp | Robot Mitsubishi tự thực thi (Playback) — PLC cấp tín hiệu cho phép |

## 3. Mô hình phân cấp điều khiển

```mermaid
flowchart TB
    L3["Lớp giám sát<br/>HMI GOT1000"]
    L2["Lớp điều phối<br/>PLC Mitsubishi Q00UJCPU"]
    L1A["Lớp thực thi<br/>Controller Nachi MZ07"]
    L1B["Lớp thực thi<br/>Controller Mitsubishi RV-4FR-R-SH"]
    L0["Lớp hiện trường<br/>Cảm biến · Băng tải · Đèn báo"]

    L3 <--> L2
    L2 <--> L1A
    L2 <--> L1B
    L2 <--> L0
```

**Nguyên tắc thiết kế:** PLC là *bộ điều phối* chứ không phải bộ nội suy quỹ đạo. PLC quyết định **khi nào** robot được phép chạy; robot tự quyết định **chạy như thế nào**. Cách phân chia này giữ chương trình PLC gọn, giảm số tín hiệu phải đấu dây, và cho phép chỉnh quỹ đạo robot mà không cần sửa chương trình PLC.

## 4. Bốn thành phần chính

### 4.1 Robot Nachi MZ07
Thực hiện nhiệm vụ Pick & Place sản phẩm từ vị trí cấp phôi lên băng tải trung chuyển. Robot 6 bậc tự do, tay gắp khí nén kiểu kẹp song song. Chạy chế độ **Playback** với chương trình đã dạy sẵn, khởi động bằng tín hiệu ngoài từ PLC.

### 4.2 Băng tải (Conveyor)
Trung chuyển sản phẩm từ vùng Robot Nachi đến vùng Robot Mitsubishi. Hai chức năng:
- Vận chuyển sản phẩm đến khu vực xếp pallet
- Điều tiết khoảng cách giữa các sản phẩm (mỗi lần chỉ một sản phẩm trên băng)

### 4.3 Robot Mitsubishi MELFA RV-4FR-R-SH
Thực hiện Palletizing — xếp sản phẩm lên pallet theo ma trận 3×3, chồng 3 lớp (27 sản phẩm). Robot 6 bậc tự do, dụng cụ là giác hút chân không. Chạy chế độ **Playback**.

### 4.4 PLC Mitsubishi Q00UJCPU
Điều khiển trung tâm toàn bộ hệ thống: băng tải, cảm biến, giao tiếp I/O với Robot Nachi, quản lý chu trình và bộ đếm.

### 4.5 HMI GOT1000
Giao diện vận hành và giám sát trực quan cho người dùng: nút Start/Stop/Reset, đèn báo RUNNING, hai bộ đếm sản phẩm.

## 5. Luồng dữ liệu giữa các bộ điều khiển

```mermaid
flowchart LR
    HMI["HMI GOT1000"] -->|"Lệnh Start / Stop / Reset"| PLC
    PLC["PLC Q00UJCPU"] -->|"Trạng thái · Bộ đếm"| HMI
    PLC -->|"9 tín hiệu số<br/>Y81…Y89 → I02…I10"| NC["Controller Nachi"]
    NC -->|"1 tín hiệu phản hồi<br/>O13 → X6C"| PLC
    SEN["Cảm biến X22 / X23"] -->|"Trạng thái vật"| PLC
    PLC -->|"Y41 Cho phép chạy"| CV["Băng tải"]
    PLC -->|"Y40"| LAMP["Đèn RUNNING"]
```

Tổng cộng chỉ **10 tín hiệu số** giữa PLC và Robot Nachi (9 ra + 1 vào) là đủ để đồng bộ hoàn chỉnh — đây là ưu điểm lớn của mô hình external signal start so với việc dùng bus truyền thông phức tạp.

---

**Xem tiếp:** [02 — Danh mục phần cứng](02-hardware.md)
