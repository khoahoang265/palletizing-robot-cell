# PLC — Mitsubishi Q00UJCPU

## Nội dung thư mục

| File | Mô tả |
|------|-------|
| `main_ladder.il` | ✅ **Chương trình thật** — 18 rung, chép lại từ 9 ảnh chụp màn hình GX Works2 |

📖 **Phân tích chi tiết kèm ảnh ladder gốc:** [`docs/07-plc-ladder.md`](../docs/07-plc-ladder.md)

## 1. Cấu hình phần cứng

| Mục | Giá trị |
|-----|---------|
| CPU | Q00UJCPU (MELSEC-Q Universal) |
| Phần mềm | GX Works2 |
| Kết nối | USB / RS-232 tới cổng lập trình CPU |
| Số rung | 18 (step 0 → 95) |

## 2. Cấu trúc chương trình

| Khối | Rung | Nội dung |
|------|------|----------|
| Cờ IDLE | 0 | `M10` = ON khi không bước nào chạy |
| Băng tải | 9 | `Y41` = NOT `M10` |
| **A — Khởi tạo** | 11–54 | 4 bước `M11`…`M14`: Motor ON → Reset → Stroke → Start playback |
| **B — Vòng lặp** | 60–89 | 4 bước `M15`…`M18`: trễ 2 s → kích `Y89` → chờ `X6C` → chờ `X22` → lặp |
| Ngõ ra phụ | 95 | `Y80` điều khiển từ HMI qua `M0` |

## 3. Bảng device

| Device | Chức năng |
|--------|-----------|
| `M0` | Từ HMI — điều khiển `Y80` |
| `M10` | Cờ IDLE (không bước nào ON) |
| `M11` | Bước 1 — Motor ON (`Y88`) |
| `M12` | Bước 2 — Reset (`Y87`) |
| `M13` | Bước 3 — Stroke (`Y84`) |
| `M14` | Bước 4 — Start playback (`Y85`) |
| `M15` | Bước 5 — trễ 2 s trước chu kỳ |
| `M16` | Bước 6 — kích Nachi (`Y89`) |
| `M17` | Bước 7 — chờ `X6C`, bật đèn (`Y40`) |
| `M18` | Bước 8 — chờ `X22`, khép vòng lặp |
| `T1`…`T4` | `K5` = 0,5 s |
| `T5` | `K20` = 2,0 s — đệm giữa các chu kỳ |

## 4. Vì sao dùng chuỗi bước tự giữ

Mỗi bước theo đúng một mẫu:

```
LD   M11        ; bước trước
AND  T1         ; điều kiện chuyển bước
OR   M12        ; tự giữ
ANI  X24        ; Stop cắt bước
ANI  M13        ; bước SAU tắt bước NÀY
OUT  M12
```

- **Chẩn đoán nhanh:** mỗi thời điểm chỉ một bit `M` sáng — monitor là biết ngay hệ thống đang ở đâu.
- **Stop đồng nhất:** `ANI X24` có ở mọi bước, nhấn Stop dừng toàn bộ trong một chu kỳ quét.
- **Dễ mở rộng:** thêm công đoạn = thêm một bit và hai rung, không phải sửa lại logic cũ.

## 5. Ba điểm cần lưu ý khi bảo trì

### 5.1 ⚠️ Double coil `Y85` (rung 41 và 54)

`Y85` là cuộn dây ở cả hai rung. Rung 54 ghi đè rung 41, nên **`Y85` ở rung 41 không có tác dụng**. Hệ thống vẫn chạy đúng, nhưng nên xoá `Y85` khỏi rung 41 để hết cảnh báo và tránh hiểu nhầm. [Chi tiết](../docs/07-plc-ladder.md#5-phát-hiện-lỗi--double-coil-y85-rung-41-và-rung-54)

### 5.2 ⚠️ `X21` vs `X23`

Bảng I/O khai báo `Sensor_limit: X023` nhưng chương trình dùng `X21`. Nhiều khả năng bảng I/O ghi nhầm. Cần đối chiếu lại trong GX Works2.

### 5.3 ⚠️ Băng tải không dừng theo cảm biến

`Y41 = NOT M10` nên băng tải chạy suốt trong khi chu trình hoạt động. Khác với mô tả quy trình trong báo cáo. [Cách sửa](../docs/07-plc-ladder.md#7-băng-tải-chạy-suốt-không-dừng-theo-cảm-biến)

## 6. Hướng dẫn nhập chương trình vào GX Works2

1. `Project → New` → Series **QCPU (Q mode)** → Type **Q00UJ**.
2. `Parameter → PLC Parameter → I/O Assignment` — khai báo module I/O khớp rack thực tế.
3. Mở `MAIN` → chế độ nhập **Ladder**, nhập 18 rung theo `main_ladder.il`.
4. `Convert → Build` (F4). GX Works2 sẽ cảnh báo double coil `Y85` — xem mục 5.1.
5. `Online → Write to PLC` → chọn `Program` + `Parameter`.
6. Chuyển CPU sang `RUN`, kiểm tra đèn `RUN` sáng và `ERR` tắt.

## 7. Kiểm tra sau khi nạp

`Online → Monitor → Start Monitoring`, theo dõi theo thứ tự:

- [ ] Trạng thái nghỉ: `M10` ON, `Y41` OFF
- [ ] Nhấn `X20` (Start) → `M11` ON, `M10` OFF, `Y88` ON, `Y41` ON
- [ ] Sau 0,5 s → `M12` ON, `Y87` ON
- [ ] Sau 0,5 s → `M13` ON, `Y84` ON
- [ ] Sau 0,5 s → `M14` ON, `Y85` ON
- [ ] Khi `X21` ON → `M15` ON, `T5` bắt đầu đếm
- [ ] Sau 2 s → `M16` ON, `Y89` ON — robot Nachi bắt đầu chạy
- [ ] Robot báo xong → `X6C` ON → `M17` ON, `Y40` ON (đèn sáng)
- [ ] Có sản phẩm mới → `X22` ON → `M18` ON
- [ ] `X21` ON → quay lại `M15` — vòng lặp khép kín
- [ ] Nhấn `X24` (Stop) → toàn bộ `M11`…`M18` OFF, `M10` ON, `Y41` OFF

---

**Xem thêm:** [Phân tích ladder đầy đủ](../docs/07-plc-ladder.md) · [Bảng ánh xạ I/O](../docs/03-io-mapping.md)
