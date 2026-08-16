;==============================================================================
;  CHUONG TRINH THAT - PLC MITSUBISHI Q00UJCPU
;  Du an : Palletizing cell (Nachi MZ07 + Mitsubishi RV-4FR-R-SH)
;
;  NGUON: chep lai tu 9 anh chup man hinh GX Works2 trong bao cao goc (.docx)
;  Tong cong 18 rung, step 0 -> step 95.
;  Day la NOI DUNG THUC TE, khong phai ban gia dinh.
;  Cu phap MELSEC Instruction List, chu thich bang ";".
;==============================================================================

;------------------------------------------------------------------------------
;  BANG DEVICE (theo bao cao goc + doc tu ladder)
;------------------------------------------------------------------------------
;  INPUT                              OUTPUT
;    X20  Start                         Y40  Lamp_start
;    X21  (dung o rung 60 - KHONG co    Y41  Conveyor
;          trong bang I/O cua bao cao)  Y80  (rung 95 - khong co trong bang I/O)
;    X22  Sensor_start                  Y84  Nachi I05  Stroke
;    X24  Stop                          Y85  Nachi I06  Start
;    X6C  Nachi_Cycle_Done (o13)        Y87  Nachi I08  Reset
;                                       Y88  Nachi I09  Motor ON
;    X23  Sensor_limit  <- co trong     Y89  Nachi I10  Nachi_start
;         bang I/O nhung KHONG duoc
;         dung trong chuong trinh
;
;  BIT NOI BO                         TIMER
;    M0   (tu HMI - dieu khien Y80)     T1  K5   0.5 s
;    M10  Co IDLE (khong buoc nao ON)   T2  K5   0.5 s
;    M11  Buoc 1 - Motor ON             T3  K5   0.5 s
;    M12  Buoc 2 - Reset                T4  K5   0.5 s
;    M13  Buoc 3 - Stroke               T5  K20  2.0 s
;    M14  Buoc 4 - Start playback
;    M15  Buoc 5 - Tre truoc chu ky
;    M16  Buoc 6 - Kich Nachi
;    M17  Buoc 7 - Cho Nachi bao xong
;    M18  Buoc 8 - Cho co san pham
;==============================================================================


;==============================================================================
;  RUNG 0  (step 0)  -  CO IDLE
;  M10 = ON khi KHONG co buoc nao dang chay
;==============================================================================
        LDI     M11
        ANI     M12
        ANI     M13
        ANI     M14
        ANI     M15
        ANI     M16
        ANI     M17
        ANI     M18
        OUT     M10


;==============================================================================
;  RUNG 9  (step 9)  -  BANG TAI
;  Y41 = NOT M10  ->  bang tai chay khi CO bat ky buoc nao dang hoat dong
;==============================================================================
        LDI     M10
        OUT     Y41


;==============================================================================
;  KHOI A - 4 BUOC KHOI TAO CONTROLLER NACHI (chi chay 1 lan)
;==============================================================================

; --- RUNG 11 (step 11) : BUOC 1 - vao che do chay ---
        LD      M10             ; dang o trang thai idle
        AND     X20             ; nhan nut Start
        OR      M11             ; tu giu
        ANI     X24             ; Stop cat buoc
        ANI     M12             ; buoc sau ON thi buoc nay tat
        OUT     M11

; --- RUNG 17 (step 17) : Motor ON + dem 0.5s ---
        LD      M11
        OUT     Y88             ; Nachi I09 - Motor ON
        OUT     T1  K5          ; 0.5 s

; --- RUNG 23 (step 23) : BUOC 2 ---
        LD      M11
        AND     T1
        OR      M12
        ANI     X24
        ANI     M13
        OUT     M12

; --- RUNG 29 (step 29) : Reset + dem 0.5s ---
        LD      M12
        OUT     Y87             ; Nachi I08 - Reset
        OUT     T2  K5          ; 0.5 s

; --- RUNG 35 (step 35) : BUOC 3 ---
        LD      M12
        AND     T2
        OR      M13
        ANI     X24
        ANI     M14
        OUT     M13

; --- RUNG 41 (step 41) : Stroke + dem 0.5s ---
        LD      M13
        OUT     Y85             ; !! DOUBLE COIL - xem ghi chu [2] !!
        OUT     Y84             ; Nachi I05 - Stroke
        OUT     T3  K5          ; 0.5 s

; --- RUNG 48 (step 48) : BUOC 4 ---
        LD      M13
        AND     T3
        OR      M14
        ANI     X24
        ANI     M15
        OUT     M14

; --- RUNG 54 (step 54) : Start playback + dem 0.5s ---
        LD      M14
        OUT     Y85             ; Nachi I06 - Start playback
        OUT     T4  K5          ; 0.5 s


;==============================================================================
;  KHOI B - 4 BUOC VONG LAP CHU KY (lap lai cho moi san pham)
;==============================================================================

; --- RUNG 60 (step 60) : BUOC 5 - diem vao vong lap ---
        LD      M14             ; tu khoi tao di xuong
        AND     T4
        OR      M18             ; HOAC quay vong tu buoc 8
        AND     X21             ; can dieu kien cam bien X21
        OR      M15             ; tu giu
        ANI     X24
        ANI     M16
        OUT     M15

; --- RUNG 68 (step 68) : Dem 2.0s truoc khi kich robot ---
        LD      M15
        OUT     T5  K20         ; 2.0 s

; --- RUNG 73 (step 73) : BUOC 6 ---
        LD      M15
        AND     T5
        OR      M16
        ANI     X24
        ANI     M17
        OUT     M16

; --- RUNG 79 (step 79) : Kich chu trinh Nachi ---
        LD      M16
        OUT     Y89             ; Nachi I10 - Nachi_start (giai phong WAIT I[I10])

; --- RUNG 81 (step 81) : BUOC 7 - cho Nachi bao hoan tat ---
        LD      M16
        AND     X6C             ; Nachi_Cycle_Done (tu O13 cua robot)
        OR      M17
        ANI     X24
        ANI     M18
        OUT     M17

; --- RUNG 87 (step 87) : Den bao ---
        LD      M17
        OUT     Y40             ; Lamp_start

; --- RUNG 89 (step 89) : BUOC 8 - cho co san pham roi quay lai buoc 5 ---
        LD      M17
        AND     X22             ; Sensor_start - co san pham tai vi tri cap phoi
        OR      M18
        ANI     X24
        ANI     M15             ; buoc 5 ON thi buoc 8 tat  -> khep vong lap
        OUT     M18


;==============================================================================
;  RUNG 95 (step 95)  -  NGO RA Y80
;==============================================================================
        LDI     M0              ; M0 khong duoc ghi trong ladder -> tu HMI
        OUT     Y80


;==============================================================================
;  HET CHUONG TRINH
;==============================================================================
        END


;==============================================================================
;  GHI CHU KY THUAT
;==============================================================================
;
;  [1] KIEN TRUC 2 KHOI
;      M11-M14 : khoi tao controller Nachi, CHI CHAY MOT LAN
;                Motor ON -> Reset -> Stroke -> Start playback
;      M15-M18 : vong lap chu ky, LAP LAI cho moi san pham
;                Tre 2s -> Kich Y89 -> Cho X6C -> Cho X22 -> quay lai M15
;      Rung 60 la diem noi: nhan dau vao tu CA HAI phia (M14 khi khoi tao xong,
;      M18 khi quay vong).
;
;  [2] !! DOUBLE COIL Y85 - RUNG 41 VA RUNG 54 !!
;      Y85 xuat hien lam CUON DAY o ca hai rung. Trong mot chu ky quet PLC,
;      rung sau ghi de rung truoc:
;
;        Khi M13 ON, M14 OFF:
;          rung 41 dat Y85 = 1
;          rung 54 dat Y85 = 0   <-- ghi de, ket qua cuoi chu ky quet la 0
;
;      => Y85 tai rung 41 KHONG BAO GIO co tac dung. Y85 chi thuc su len
;         trong buoc M14.
;
;      Ket qua van dung y do thiet ke (Stroke o buoc M13, Start o buoc M14),
;      nhung rung 41 chua mot lenh vo nghia va GX Works2 se canh bao
;      "double coil". NEN XOA Y85 khoi rung 41 khi bao tri.
;
;  [3] LENH STOP (X24) CHEN VAO MOI BUOC
;      Tat ca 8 rung buoc deu co ANI X24. Nhan Stop -> toan bo M11..M18 tat
;      trong 1 chu ky quet -> M10 len -> Y41 (bang tai) tat theo.
;      Day la cach dung bit IDLE rat gon: chi 1 rung cho bang tai.
;
;  [4] CAC DIEM CAN DOI CHIEU LAI
;      - X23 (Sensor_limit) co trong bang I/O nhung KHONG xuat hien trong
;        chuong trinh. Nguoc lai X21 duoc dung o rung 60 nhung KHONG co
;        trong bang I/O.  -> nhieu kha nang bang I/O ghi nham X21 thanh X23.
;      - Y80 (rung 95) khong co trong bang I/O; M0 khong duoc ghi o dau trong
;        ladder nen phai den tu HMI.
;      - Y41 = NOT M10 nen bang tai CHAY SUOT trong khi chu trinh hoat dong.
;        Khong co rung nao cat bang tai theo cam bien. Viec dinh vi san pham
;        dua vao dieu kien X21 o rung 60 (cho), khong phai dung bang tai.
;==============================================================================
