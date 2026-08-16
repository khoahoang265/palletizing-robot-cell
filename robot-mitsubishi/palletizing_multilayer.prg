' ============================================================
' CHUONG TRINH XEP PALET NHIEU LOP - MITSUBISHI MELFA BASIC IV
' Robot: RV-4FR-R-SH
' ============================================================
' DIEM TEACHING (6 diem):
'   P1 = Vi tri an toan (Home/Safe)
'   P2 = Vi tri gap (Pick) - co dinh
'   P3 = Goc palet (Start - goc thu 1)
'   P4 = Cuoi hang A (goc thu 2)
'   P5 = Cuoi hang B (goc thu 3)
'   P6 = Goc cheo (goc thu 4)
' ============================================================
  M1 = 3                ' SO COT
  M2 = 3                ' SO HANG
  M3 = 50.0             ' Khoang cach tiep can (mm)
  M4 = 50               ' Toc do di chuyen (%)
  M5 = 20               ' Toc do tiep can (%)
  M6 = 1                ' Bo dem san pham trong 1 lop
  M7 = 0                ' Bo dem LOP (bat dau tu 0)
  M8 = 3                ' TONG SO LOP muon xep
  M9 = 30.0             ' CHIEU CAO MOI LOP (mm)
' ============================================================
' KHOI TAO
' ============================================================
*INIT
  M6 = 1
  M7 = 0
  SERVO ON
  DLY 0.5
  OVRD M4
  HClose 1
  DLY 0.3
  MOV P1
  DLY 0.5

' ============================================================
' DINH NGHIA PALET
' ============================================================
  DEF PLT 1, P3, P4, P5, P6, M1, M2, 1

' ============================================================
' VONG LAP LOP
' ============================================================
*LAYER_LOOP
  M6 = 1               ' Reset bo dem san pham moi lop

' ============================================================
' VONG LAP XEP TRONG 1 LOP
' ============================================================
*LOOP
  ' ---- GAP (PICK) ----
  GOSUB *PICK

  ' ---- TINH VI TRI DAT TU PALET ----
  P10 = PLT 1, M6

  ' ---- NANG Z LEN THEO LOP ----
  P10.Z = P10.Z + (M9 * M7)

  ' ---- DAT (PLACE) ----
  GOSUB *PLACE

  ' ---- DEM VA KIEM TRA ----
  M6 = M6 + 1
  IF M6 <= (M1 * M2) THEN *LOOP

  ' ---- XONG 1 LOP -> CHUYEN LOP TIEP ----
  M7 = M7 + 1
  IF M7 < M8 THEN *LAYER_LOOP

  ' ---- HOAN THANH TAT CA LOP ----
  MOV P1
  M6 = 1
  M7 = 0
  HLT
  END

' ============================================================
' CHUONG TRINH CON: GAP SAN PHAM
' ============================================================
*PICK
  OVRD M4
  MOV P1
  MOV P2, -M3
  OVRD M5
  MVS P2
  HOpen 1
  DLY 0.5
  MVS P2, -M3
  OVRD M4
  RETURN

' ============================================================
' CHUONG TRINH CON: DAT SAN PHAM
' ============================================================
*PLACE
  OVRD M4
  MOV P1
  MOV P10, -M3
  OVRD M5
  MVS P10
  HClose 1
  DLY 0.3
  MVS P10, -M3
  OVRD M4
  RETURN
