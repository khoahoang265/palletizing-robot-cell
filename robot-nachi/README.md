# Robot Nachi MZ07 — Program No. 5 “GAP VAT”

## Nội dung thư mục

| File | Mô tả |
|------|-------|
| `prog5_GAP_VAT.job` | ✅ **Chương trình thật** — chép lại từ ảnh chụp Teach Pendant (21 steps) |

## 1. Thông số robot

| Mục | Giá trị |
|-----|---------|
| Model | Nachi MZ07 — 6 bậc tự do, tải trọng 7 kg |
| Controller | Nachi FD |
| Unit / Mechanism | `UNIT1` / `MI: W7O7-01` |
| Tool | Tay gắp khí nén kiểu kẹp song song |
| Chế độ vận hành | **Playback** — khởi động bằng tín hiệu ngoài từ PLC |
| Chương trình | **Program No. 5**, tên `GAP VAT`, **21 steps** |
| Điều kiện mặc định | `300 mm/s  LIN  A8  T1  S1` |

## 2. Toàn bộ chương trình

```
Step | Lệnh                          | Tốc độ / Kiểu        | Chú thích pendant
-----+-------------------------------+----------------------+---------------------
  0  | [START]                       |                      |
  1  | REM["GAP VAT"]                |                      | FN99 ;Comment
  2  | CALLP[9011](HAND OPEN)        |                      | FN80 ;Program call
  3  | WAIT I[I10]                   |                      | FN525;Wait input cond
  4  |                               | 50.0 %    JOINT A8 T1|
  5  |                               | 50.0 %    JOINT A1 T1| S2
  6  |                               | 10.0 mm/s LIN   A1 T1| S2
  7  | CALLP[9012](HAND CLOSE)       |                      | FN80 ;Program call
  8  |                               | 10.0 mm/s LIN   A1 T1| S2
  9  |                               | 50.0 %    JOINT A8 T1|
 10  |                               | 50.0 %    JOINT A8 T1|
 11  |                               | 50.0 %    JOINT A1 T1| S2
 12  |                               | 10.0 mm/s LIN   A8 T1|
 13  | CALLP[9011](HAND OPEN)        |                      | FN80 ;Program call
 14  |                               | 50.0 %    JOINT A8 T1|
 15  |                               | 50.0 %    JOINT A8 T1|
 16  |                               | 50.0 %    JOINT A8 T1|
 17  | SET[O13]                      |                      | FN22 ;Output signal set
 18  | DELAY[1]                      |                      | FN60 ;Timer delay
 19  | RESET[O13]                    |                      | FN04 ;Output signal reset
 20  |                               | 50.0 %    JOINT A1 T1| S2
 21  | [END]                         |                      | FN92 ;End
```

## 3. Phân đoạn chức năng

| Steps | Giai đoạn | Nội dung |
|:-----:|-----------|----------|
| 1–2 | Chuẩn bị | Ghi chú tên + mở tay gắp trước khi chờ |
| **3** | **Bắt tay PLC** | `WAIT I[I10]` — dừng chờ cho đến khi PLC đặt `Y89` = ON |
| 4–6 | Tiếp cận vị trí gắp | JOINT nhanh → LIN 10 mm/s hạ thẳng xuống |
| 7 | Kẹp | `CALLP[9012]` HAND CLOSE |
| 8 | Rút lên | LIN 10 mm/s nâng thẳng |
| 9–12 | Di chuyển tới băng tải | JOINT nhanh → LIN 10 mm/s hạ xuống |
| 13 | Thả | `CALLP[9011]` HAND OPEN |
| 14–16 | **Về Home** | Rời khỏi vùng băng tải **trước khi** báo PLC |
| **17–19** | **Báo hoàn tất** | `SET[O13]` → `DELAY[1]` → `RESET[O13]` — phát xung 1 giây |
| 20–21 | Kết thúc | Về vị trí cuối, `[END]` — quay lại chờ ở Step 3 |

## 4. Mô hình external signal start

PLC **không** gửi toạ độ cho robot. PLC mô phỏng các nút nhấn vật lý trên controller và kích chu trình qua một tín hiệu duy nhất:

```
PLC bật Y88 → I09 Motor ON      : cấp nguồn servo
PLC bật Y81/Y82 → I02/I03       : chọn chương trình
PLC xung Y85 → I06 Start        : robot vào chế độ Playback
                                  ↓
                    Robot chạy tới Step 3 (WAIT I[I10]) và dừng chờ
                                  ↓
PLC bật Y89 → I10               : robot thực thi Step 4…16
                                  ↓
Robot SET O13 → X6C (1 giây)    : báo PLC đã xong  ← Step 17-19
PLC tắt Y89                     : nhả trigger, chờ chu kỳ sau
```

Chỉ **10 tín hiệu số** (9 ra + 1 vào) là đủ đồng bộ hoàn chỉnh — không cần module truyền thông, không cần cấu hình mạng.

## 5. Chương trình con điều khiển tay gắp

| Program No. | Tên | Chức năng |
|:-----------:|-----|-----------|
| `9011` | **HAND OPEN** | Mở tay gắp khí nén |
| `9012` | **HAND CLOSE** | Đóng tay gắp khí nén |

Hai chương trình con chứa lệnh điều khiển van khí nén và thời gian trễ cho xy-lanh. Tách riêng là cách làm đúng:

- Sửa thời gian trễ **một lần**, áp dụng cho mọi vị trí gọi
- Đổi loại tay gắp chỉ cần sửa 2 chương trình con, không đụng đến quỹ đạo
- Chương trình chính đọc dễ hiểu hơn nhiều

## 6. Ba kỹ thuật đáng chú ý trong chương trình

### 6.1 Về Home **trước khi** phát `O13` (Steps 14–16 → 17)

Đây là điểm an toàn quan trọng nhất. Nếu đảo ngược thứ tự, PLC sẽ cho băng tải chạy trong lúc tay gắp còn nằm trong vùng thả → **va chạm cơ khí**. Đây chính là cách **interlock #2** được thực thi ở phía robot.

### 6.2 `O13` là **xung**, không phải mức giữ (Steps 17–19)

```
SET[O13]  →  DELAY[1]  →  RESET[O13]
```

Độ dài 1 giây đủ dài để PLC (chu kỳ quét ~10–50 ms) bắt được chắc chắn. Sau `RESET`, tín hiệu về 0 nên chu kỳ sau không bị hiểu nhầm là "đã xong".

### 6.3 Mức chính xác `A1` vs `A8` — tối ưu chu kỳ

Nachi FD dùng thang accuracy từ `A1` (chính xác nhất, robot dừng hẳn tại điểm) đến `A8` (thô nhất, robot cắt góc và chạy mượt qua điểm).

| Mức | Dùng tại | Mục đích |
|:---:|----------|----------|
| `A1` | Step 5, 6, 8, 11, 20 — các điểm **gắp/thả** và tiếp cận | Cần đúng vị trí, sai số nhỏ |
| `A8` | Step 4, 9, 10, 12–16 — các đoạn **di chuyển tự do** | Cho robot cắt góc để chạy nhanh và mượt |

> 💡 Nếu đặt `A1` cho tất cả các điểm, robot phải dừng hẳn tại mỗi điểm — chu kỳ chậm hơn đáng kể mà không được lợi gì. Việc phân biệt A1/A8 theo từng đoạn là dấu hiệu của người lập trình có kinh nghiệm.

### 6.4 Tốc độ 10 mm/s tại các đoạn hạ/nâng (Steps 6, 8, 12)

Các đoạn tiếp xúc với sản phẩm chạy `LIN 10 mm/s` — rất chậm, để giảm rung, tăng độ chính xác đặt và tránh làm xê dịch sản phẩm. Các đoạn còn lại chạy `JOINT 50%` để bù lại thời gian. Cùng triết lý với chương trình Mitsubishi: **nhanh khi bay, chậm khi chạm**.

## 7. Quy trình dạy điểm

1. Chuyển công tắc trên Teach Pendant sang chế độ **TEACH**.
2. Bật `MOTOR ON`, mở **Program No. 5**.
3. Giữ nút `ENABLE` (deadman), dùng phím jog `X±` `Y±` `Z±` `RX±` `RY±` `RZ±` di chuyển robot.
4. Tại mỗi vị trí, ghi điểm và đặt đúng tốc độ / kiểu nội suy / mức accuracy theo bảng ở mục 2.
5. Chuyển sang **PLAYBACK**, chạy `Step Continue` từng bước ở override **10 %**.
6. Tăng dần override: 10 % → 20 % → 50 % (giá trị đang dùng trong hệ thống thật).

## 8. Xử lý sự cố thường gặp

| Hiện tượng | Nguyên nhân có thể | Cách kiểm tra |
|------------|--------------------|---------------|
| Robot đứng yên ở Step 3 | PLC chưa bật `Y89` → `I10` | Monitor `Y89` trong GX Works2, kiểm tra dây tới `I10` |
| Robot chạy liên tục không dừng | `Y89` bị giữ ON — PLC không nhả trigger | Kiểm tra rung `LD M21 / ANI X6C / OUT Y89` trong chương trình PLC |
| PLC không nhận `X6C` | Đứt dây `O13`, hoặc `DELAY[1]` bị sửa quá ngắn | Monitor `X6C`, kiểm tra Step 18 còn `DELAY[1]` |
| Robot chạy sai chương trình | Sai tổ hợp bit `Y81`/`Y82` → `I02`/`I03` | Xem số Program hiển thị trên pendant có phải **5** không |
| Robot dừng giữa chừng, báo `ERR` | `Y86` (Stop) bị kích do watchdog PLC | Kiểm tra timer `T3` trong chương trình PLC |
| Tay gắp không kẹp chắc | Áp suất khí nén thấp, hoặc trễ trong `CALLP[9012]` quá ngắn | Kiểm tra đồng hồ áp suất, mở Program 9012 xem thời gian trễ |

## 9. Các điểm cần xác nhận lại trên pendant

Không đọc rõ được từ ảnh chụp:

- **Ý nghĩa cột `S1` / `S2`** trên dòng điều kiện chuyển động
- **Toạ độ cụ thể** của các điểm dạy (không hiển thị ở chế độ list)
- **Tổ hợp bit `Y81`/`Y82` → `I02`/`I03` tương ứng Program No. 5.** Hai bit chỉ mã hoá được 0–3, nhưng chương trình đang chạy là số 5 — cần mở màn hình cài đặt **External Signal** của controller để biết trọng số từng bit và cách chọn Program 5.

---

**Xem thêm:** [Bảng ánh xạ I/O](../docs/03-io-mapping.md) · [Trình tự & interlock](../docs/04-sequence-and-interlocks.md) · [Chương trình Mitsubishi](../robot-mitsubishi/README.md)
