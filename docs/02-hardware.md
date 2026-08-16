# 02 — Danh mục & thông số phần cứng

## 1. Tổng quan cell

![Tổng quan cell](images/01-cell-overview.jpg)

Bố trí trên một bàn thao tác nhôm định hình: Robot Nachi MZ07 bên trái, băng tải trung chuyển ở giữa, Robot Mitsubishi RV-4FR-R-SH bên phải, tủ điều khiển và hộp I/O đặt phía sau.

---

## 2. Hệ PLC

| Thiết bị | Model | Ghi chú |
|----------|-------|---------|
| Nguồn | Power Supply module | Cấp nguồn cho rack MELSEC-Q |
| CPU | **Q00UJCPU** | Mitsubishi MELSEC-Q Universal series, CPU điều khiển trung tâm |
| HMI | **GOT1000** | Màn hình cảm ứng màu, kết nối trực tiếp CPU |
| Cảm biến vật | Cảm biến quang | Đấu vào `X22` — phát hiện có/không có sản phẩm tại vị trí cấp phôi |
| Cảm biến giới hạn | Cảm biến quang | Đấu vào `X23` — phát hiện sản phẩm tới cuối băng tải |
| Băng tải | Belt conveyor | Điều khiển qua `Y41` |

### 2.1 Cụm truyền động băng tải

![Cụm truyền động băng tải](images/04-conveyor-drive.jpg)

| Bộ phận | Ghi chú |
|---------|---------|
| Động cơ | Động cơ cảm ứng AC (Oriental Motor) |
| Hộp giảm tốc | **Oriental Motor 3GN25K** gear head — tỉ số truyền 1:25 |
| Truyền động | Bộ bánh răng + đai dẹt (flat belt) |
| Bộ điều tốc | Speed controller có ngõ CW / CCW / BRAKE |
| Cảm biến | Cảm biến quang đặt ở hai đầu băng tải |

> 💡 **Ghi chú kỹ thuật:** hộp giảm tốc tỉ số 1:25 cho tốc độ băng tải chậm và mô-men lớn — phù hợp bài toán palletizing vì sản phẩm cần dừng chính xác tại vị trí cảm biến, tránh trôi quá vị trí gắp của robot.

---

## 3. Hệ Robot Nachi

![Robot Nachi MZ07 và tay gắp khí nén](images/02-nachi-mz07-gripper.jpg)

| Thiết bị | Thông số |
|----------|----------|
| Cánh tay | **Nachi MZ07** — robot khớp nối 6 bậc tự do |
| Tải trọng | 7 kg |
| Controller | Bộ điều khiển Nachi (dòng FD/CFD), có cổng I/O ngoại vi |
| Teach Pendant | Dạy điểm, chọn chế độ Teach / Playback |
| Nút nhấn trên controller | Motor ON, Start, Stop, Reset |
| Tool | Tay gắp khí nén kiểu kẹp song song (pneumatic parallel gripper), dẫn động bằng xy-lanh khí |
| Nguồn khí | Khí nén qua van điện từ SMC |

### 3.1 Vai trò trong hệ thống
Robot Nachi đứng ở đầu dây chuyền, gắp sản phẩm từ vị trí cấp phôi và đặt lên băng tải trung chuyển. Do sản phẩm ở đây là chi tiết kim loại dạng trụ, tay gắp kẹp cơ khí cho lực giữ chắc chắn hơn giác hút.

---

## 4. Hệ Robot Mitsubishi

![Robot Mitsubishi RV-4FR-R-SH với giác hút](images/05-mitsubishi-rv4fr-vacuum.jpg)

| Thiết bị | Thông số |
|----------|----------|
| Cánh tay | **Mitsubishi MELFA RV-4FR-R-SH** — robot khớp nối 6 bậc tự do |
| Tải trọng | 4 kg |
| Controller | Bộ điều khiển MELFA dòng CR |
| Teach Pendant | R32TB / R56TB — dạy điểm, chạy Playback |
| Tool | Giác hút chân không (vacuum suction cup) |
| Nguồn chân không | Ejector chân không, ống dẫn khí PU |

### 4.1 Vai trò trong hệ thống
Robot Mitsubishi đứng cuối dây chuyền, lấy sản phẩm tại vị trí dừng cuối băng tải và xếp lên pallet theo ma trận 3×3, chồng 3 lớp (27 sản phẩm/pallet). Giác hút được chọn vì thao tác đặt sản phẩm sát nhau trên pallet — tay gắp cơ khí sẽ va chạm với các sản phẩm đã xếp trước đó.

> 💡 **So sánh lựa chọn tool:** đây là một chi tiết thiết kế đáng chú ý của cell — hai robot dùng hai kiểu tool khác nhau vì hai bài toán khác nhau. Gắp phôi rời rạc → kẹp cơ khí; đặt sản phẩm sát nhau → hút chân không.

---

## 5. Khối đấu nối I/O

![Hộp đấu nối I/O MM-VC300](images/03-io-terminal-box.jpg)

| Thông số | Giá trị |
|----------|---------|
| Model | **MM-VC300** — hộp I/O số VC 16 điểm |
| Cấu hình | 8 điểm Input Port (bit 0…7) + 8 điểm Output Port (bit 0…7) |
| Điện áp | DC 24 V |
| Kiểu đấu | Jack cắm banana + dây patch màu (đỏ / xanh lá / xám) |
| Bảo vệ | Nút dừng khẩn cấp (非常停止) tích hợp trên mặt hộp |

Hộp này là thiết bị đào tạo (bộ kit JICA) cho phép đấu lại cấu hình I/O nhanh mà không cần bắt vít terminal — rất phù hợp môi trường thực hành, đồng thời hiển thị trực quan trạng thái từng bit qua đèn LED.

---

## 6. Bảng tổng hợp thiết bị

| # | Thiết bị | Model | Số lượng |
|---|----------|-------|----------|
| 1 | PLC CPU | Mitsubishi Q00UJCPU | 1 |
| 2 | Màn hình HMI | Mitsubishi GOT1000 | 1 |
| 3 | Robot khớp nối 6 trục | Nachi MZ07 (7 kg) | 1 |
| 4 | Robot khớp nối 6 trục | Mitsubishi MELFA RV-4FR-R-SH (4 kg) | 1 |
| 5 | Băng tải + động cơ giảm tốc | Oriental Motor 3GN25K | 1 |
| 6 | Cảm biến quang | — | 2 |
| 7 | Hộp I/O số | MM-VC300 (16 điểm) | 1 |
| 8 | Tay gắp khí nén | Pneumatic parallel gripper | 1 |
| 9 | Giác hút chân không | Vacuum suction cup + ejector | 1 |
| 10 | Pallet | Ma trận 3×3 × 3 lớp (27 vị trí) | 1 |

---

**Xem tiếp:** [03 — Bảng ánh xạ I/O](03-io-mapping.md)
