# Robotic Pick & Place – Conveyor – Multi-layer 3×3 Palletizing Cell with HMI Supervision

> A dual-robot automation line: a **Nachi MZ07** picks parts from a feeding station and places them onto a transfer conveyor; a **Mitsubishi MELFA RV-4FR-R-SH** picks parts off the end of the conveyor and palletizes them in a 3×3 matrix, three layers high. The whole cell is orchestrated by a **Mitsubishi Q00UJCPU PLC** and supervised through a **GOT1000 HMI**.

[Phiên bản tiếng Việt → `README.md`](README.md)

![Cell overview](docs/images/01-cell-overview.jpg)

### Operating video

[![Watch the cell in operation](docs/media/cell-demo-poster.jpg)](docs/media/cell-demo.mp4)

*Full cycle: Nachi picks the part → transfer conveyor → Mitsubishi palletizes. 2 min 21 s · 960×540 · 12 MB*

---

## Table of contents

- [1. Overview](#1-overview)
- [2. System architecture](#2-system-architecture)
- [3. Hardware inventory](#3-hardware-inventory)
- [4. I/O signal map](#4-io-signal-map)
- [5. Operating sequence](#5-operating-sequence)
- [6. Interlocks](#6-interlocks)
- [7. Multi-layer 3×3 palletizing pattern](#7-multi-layer-33-palletizing-pattern)
- [8. HMI design](#8-hmi-design)
- [9. Repository layout](#9-repository-layout)
- [10. Deployment guide](#10-deployment-guide)
- [11. Results](#11-results)
- [12. Notes & assumptions](#12-notes--assumptions)

---

## 1. Overview

This project was carried out as part of the skills assessment **“Programming and Control of Robotic Automation Systems”** at the Training Center of the Saigon Hi-Tech Park Management Board (SHTP), Ho Chi Minh City.

**Problem statement:** build a complete production line following the chain

```
Part feeding → Nachi robot (Pick & Place) → Transfer conveyor → Mitsubishi robot (3×3 × 3-layer palletizing) → HMI supervision
```

**Scope of work:**

| # | Task | Description |
|---|------|-------------|
| 1 | PLC configuration & programming | Conveyor control, sensor signal processing, I/O interface to the robot controller |
| 2 | Nachi robot programming | Pick from the feeding position, place onto the transfer conveyor, return Home |
| 3 | Mitsubishi robot programming | Pick from the transfer station, palletize 3×3 × 3 layers |
| 4 | GOT1000 HMI design | Operating and monitoring interface for the whole line |
| 5 | Integration & commissioning | Synchronise three controllers, verify interlocks, run continuous cycles |

---

## 2. System architecture

### 2.1 Block diagram

```mermaid
flowchart LR
    subgraph OP["Operation"]
        HMI["GOT1000 HMI<br/>START / STOP / RESET<br/>CTN_1 · CTN_2 · Lamp"]
    end

    subgraph CTRL["Central control"]
        PLC["Mitsubishi PLC<br/>Q00UJCPU"]
    end

    subgraph FIELD["Field devices"]
        S1["Part sensor<br/>X22"]
        S2["End-of-conveyor sensor<br/>X23"]
        CV["Conveyor<br/>Y41"]
    end

    subgraph ROB["Robots"]
        NACHI["Nachi MZ07<br/>Pick and Place"]
        MITSU["Mitsubishi RV-4FR-R-SH<br/>Palletizing 3x3 x 3 layers"]
    end

    HMI <-->|"GOT bus"| PLC
    PLC -->|"Y40 Lamp / Y41 Conveyor"| CV
    S1 -->|"X22"| PLC
    S2 -->|"X23"| PLC
    PLC -->|"Y81..Y89 → I02..I10"| NACHI
    NACHI -->|"O13 → X6C cycle done"| PLC
    PLC -.->|"Enable signal"| MITSU
    NACHI -->|"Place part"| CV
    CV -->|"Transfer"| MITSU
    MITSU -->|"Stack layer"| PAL["Pallet 3x3 x 3 layers"]
```

### 2.2 Main components

| Component | Role |
|-----------|------|
| **Nachi MZ07 robot** | Pick & Place from the feeding position onto the transfer conveyor |
| **Conveyor** | Transfers parts from the Nachi zone to the Mitsubishi zone and regulates part spacing |
| **Mitsubishi RV-4FR-R-SH robot** | Palletizing — 3×3 matrix × 3 layers = 27 parts (Playback mode) |
| **Mitsubishi Q00UJCPU PLC** | Central controller: conveyor, sensors, robot I/O handshaking, cycle management |
| **GOT1000 HMI** | Operator interface for control and supervision |

---

## 3. Hardware inventory

### 3.1 PLC system

| Device | Notes |
|--------|-------|
| Power supply | Rack power supply |
| CPU **Q00UJCPU** | Mitsubishi MELSEC-Q series central controller |
| **GOT1000 HMI** | Touch panel for operation and supervision |
| Sensors | Part-detection sensor at the feeding position + end-of-conveyor limit sensor |
| Conveyor | Belt conveyor driven by an AC motor with gearbox (Oriental Motor `3GN25K` gear head) |

![Conveyor drive unit](docs/images/04-conveyor-drive.jpg)

### 3.2 Nachi robot system

| Device | Notes |
|--------|-------|
| **Nachi MZ07** arm | 6-axis articulated robot, 7 kg payload |
| Teach pendant | Position teaching, Teach/Playback operation |
| Controller | Robot controller with external I/O port for PLC interfacing |
| Push buttons | Motor ON, Start, Stop, Reset on the controller |
| Tool | Pneumatic parallel gripper |

![Nachi MZ07 with pneumatic gripper](docs/images/02-nachi-mz07-gripper.jpg)

### 3.3 Mitsubishi robot system

| Device | Notes |
|--------|-------|
| **Mitsubishi MELFA RV-4FR-R-SH** arm | 6-axis articulated robot, 4 kg payload |
| Teach pendant | Position teaching, Playback operation |
| Controller | CR-series robot controller |
| Tool | Vacuum suction cup |

![Mitsubishi RV-4FR-R-SH with vacuum cup](docs/images/05-mitsubishi-rv4fr-vacuum.jpg)

### 3.4 I/O wiring block

The PLC ↔ Nachi robot signal wiring is routed through an **MM-VC300 (VC 16-point) digital I/O box** with banana-jack Input/Output ports powered from DC 24 V.

![MM-VC300 I/O terminal box](docs/images/03-io-terminal-box.jpg)

---

## 4. I/O signal map

### 4.1 PLC inputs

| Signal | Address | Source | Description |
|--------|---------|--------|-------------|
| `Start` | **X20** | Push button / HMI | Start the automatic cycle |
| `Stop` | **X24** | Push button / HMI | Stop the cycle |
| `Part sensor` | **X22** | Photoelectric sensor | Detects presence/absence of a part at the feeding position |
| `Sensor limits` | **X23** | Limit sensor | Detects a part reaching the end of the conveyor → stop command |
| `Nachi_cycle_done` | **X6C** | Nachi robot `O13` | Nachi reports Pick & Place cycle complete |

### 4.2 PLC outputs

| Signal | PLC address | Destination | Description |
|--------|-------------|-------------|-------------|
| `Button Motor ON` | **Y88** | Nachi `I09` | Enable servo / motor power |
| `Button Reset` | **Y87** | Nachi `I08` | Clear robot faults |
| `Button Stop` | **Y86** | Nachi `I07` | Stop the robot — *wired through a relay (RL)* |
| `Button Start` | **Y85** | Nachi `I06` | Playback start command |
| `Button Stroke` | **Y84** | Nachi `I05` | Stroke / run-enable signal |
| `Program set bits` | **Y81, Y82** | Nachi `I02`, `I03` | 2-bit robot program selection — the cell runs **Program No. 5 “GAP VAT”** |
| `Lamp_Start` | **Y40** | Indicator lamp | System **RUNNING** lamp |
| `Conveyor` | **Y41** | Conveyor contactor | Conveyor run enable |
| `Nachi_Start` | **Y89** | Nachi `I10` | Cycle trigger — the robot blocks at Step 3 `WAIT I[I10]` |

> 📌 **Interfacing principle:** the PLC does not send coordinates to the Nachi robot. It replicates the controller's physical push buttons (Motor ON / Reset / Stop / Start / Stroke) and uses the two bits `Y81`/`Y82` to select a program number. The robot plays back a pre-taught program (**Program No. 5 “GAP VAT”**, 21 steps), waits at Step 3 `WAIT I[I10]`, and reports completion through a 1-second `O13` pulse (Steps 17–19). This is the classic **external signal start** model — simple and extremely robust on a production floor.

Full detail: [`docs/03-io-mapping.md`](docs/03-io-mapping.md)

---

## 5. Operating sequence

### 5.1 Five-step description

**Step 1 — Feeding & part detection**
Parts arrive at the pick position via the infeed conveyor. Sensor `X22` determines part presence.

**Step 2 — Nachi Pick & Place**
The robot receives the PLC signal (part position, transfer-conveyor ready), then: move to Pick → grip the part → move to Place → release onto the transfer conveyor → return Home → assert `O13` (→ `X6C`) to report completion.

**Step 3 — Transfer conveyor**
The conveyor (`Y41`) runs when a part is present **and** the palletizing robot is ready. It stops when the part reaches sensor `X23`.

**Step 4 — Palletizing robot**
The Mitsubishi robot receives the "part present at pick position" signal → picks the part with the vacuum cup → computes the target position from the 3×3 pattern → places the part on the pallet → increments the placed-part counter.

**Step 5 — HMI supervision & control**
Displays robot status, conveyor status (RUNNING) and counters; provides system Start/Stop/Reset.

### 5.2 Sequence diagram

```mermaid
sequenceDiagram
    autonumber
    participant OP as Operator (HMI)
    participant PLC as PLC Q00UJCPU
    participant NC as Nachi MZ07
    participant CV as Conveyor
    participant MT as Mitsubishi RV-4FR-R-SH

    OP->>PLC: Press START
    PLC->>OP: RUNNING lamp ON (Y40)
    PLC->>NC: Y88 Motor ON · Y81/Y82 program select
    PLC->>NC: Y85 Playback start
    PLC->>NC: Y89 Nachi_Start (releases Wait i10)
    NC->>NC: Pick at feeding position
    NC->>CV: Place part onto conveyor
    NC->>NC: Return Home
    NC-->>PLC: O13 → X6C (cycle done)
    PLC->>CV: Y41 ON — conveyor runs
    CV-->>PLC: X23 part reached the end
    PLC->>CV: Y41 OFF — conveyor stops
    PLC->>MT: Pick enable
    MT->>MT: Vacuum pick at stop position
    MT->>MT: Compute 3x3 pattern position
    MT->>MT: Place on pallet · increment counter
    MT-->>PLC: Cycle complete
    PLC->>PLC: Repeat cycle
```

### 5.3 Cycle loop

```
Feeding → Nachi pick → Conveyor → Mitsubishi → Palletize → Repeat
```

Full specification: [`docs/04-sequence-and-interlocks.md`](docs/04-sequence-and-interlocks.md)

---

## 6. Interlocks

For safe and synchronised operation:

| # | Device | Condition that **BLOCKS** operation |
|---|--------|-------------------------------------|
| 1 | Nachi picking robot | Transfer conveyor is **full** |
| 2 | Conveyor | Nachi has **not yet** completed Pick & Place |
| 3 | Mitsubishi palletizing robot | **No part** at the pick position |

These three conditions eliminate the most dangerous collisions in the cell:

- Nachi releasing a part while the conveyor is still occupied → part stacking and conveyor jam.
- Conveyor starting while the Nachi arm is still inside the drop zone → gripper collision.
- Mitsubishi lowering the vacuum cup onto an empty position → failed pick and dropped part on the next cycle.

---

## 7. Multi-layer 3×3 palletizing pattern

One pallet layer holds **9 positions**, numbered in placement order:

```
        ┌─────┬─────┬─────┐
        │  1  │  2  │  3  │   ← Row 1
        ├─────┼─────┼─────┤
        │  4  │  5  │  6  │   ← Row 2
        ├─────┼─────┼─────┤
        │  7  │  8  │  9  │   ← Row 3
        └─────┴─────┴─────┘
          Col1  Col2  Col3
```

The cell stacks **3 layers**, 30 mm apart → **27 parts per pallet**:

```
        Layer 3  (Z = +60 mm)
        Layer 2  (Z = +30 mm)
        Layer 1  (Z =   0 mm)
```

Position `n` is interpolated linearly from the four taught pallet corners (`P3`, `P4`, `P5`, `P6`). In MELFA BASIC IV this interpolation is built in via the `DEF PLT` / `PLT` instruction pair:

```basic
DEF PLT 1, P3, P4, P5, P6, M1, M2, 1   ' define a 3x3 pallet from four corners
P10 = PLT 1, M6                        ' coordinates of position M6 within the layer
P10.Z = P10.Z + (M9 * M7)              ' raise per layer: M9 = 30mm, M7 = layers done
```

Only the **four corners of the bottom layer** need teaching for all 27 positions — the upper layers are computed automatically.

See [`docs/06-palletizing-pattern.md`](docs/06-palletizing-pattern.md) and the actual program [`robot-mitsubishi/palletizing_multilayer.prg`](robot-mitsubishi/palletizing_multilayer.prg).

---

## 8. HMI design

![GOT1000 HMI screen](docs/images/06-hmi-got1000.jpg)

The **`ROBOT_NACHI PROGRAM`** screen on the GOT1000:

| Object | Type | Function |
|--------|------|----------|
| `START` | Bit switch (momentary) | Start the automatic cycle |
| `STOP` | Bit switch (momentary) | Stop the cycle |
| `RESET` | Bit switch (momentary) | Clear faults, reset counters and status |
| `CTN_1` | Numerical display | Parts picked & placed by the Nachi robot |
| `CTN_2` | Numerical display | Parts stacked on the pallet (0…27) |
| Orange round lamp | Lamp display | **RUNNING** indicator (`Y40`) |

Screen design detail: [`docs/05-hmi-design.md`](docs/05-hmi-design.md)

---

## 9. Repository layout

```
palletizing-robot-cell/
├── README.md                          # Main documentation (Vietnamese)
├── README_EN.md                       # English documentation
├── LICENSE
├── .gitignore
│
├── docs/
│   ├── 01-system-overview.md          # Overview & architecture
│   ├── 02-hardware.md                 # Hardware inventory & specifications
│   ├── 03-io-mapping.md               # PLC ↔ Robot I/O map
│   ├── 04-sequence-and-interlocks.md  # Sequence & interlock specification
│   ├── 05-hmi-design.md               # GOT1000 screen design
│   ├── 06-palletizing-pattern.md      # Multi-layer 3×3 palletizing algorithm
│   ├── 07-plc-ladder.md               # ✅ Actual PLC ladder analysis (18 rungs)
│   ├── images/                        # Field photographs + 9 ladder screenshots
│   └── media/                         # Operating video + poster frame
│
├── plc/
│   ├── README.md                      # Program analysis & GX Works2 guide
│   └── main_ladder.il                 # ✅ ACTUAL program (18 rungs, Instruction List)
│
├── robot-nachi/
│   ├── README.md                      # Program analysis & teaching procedure
│   └── prog5_GAP_VAT.job              # ✅ ACTUAL program (Program No.5, 21 steps)
│
├── robot-mitsubishi/
│   ├── README.md                      # Program analysis & RT ToolBox guide
│   └── palletizing_multilayer.prg     # ✅ ACTUAL program (MELFA BASIC IV, 3 layers)
│
├── hmi/
│   └── README.md                      # GOT1000 object list & device tags
│
├── reference/
│   └── README.md                      # List of source material used
│
├── site/
│   └── build.py                       # Builds the GitHub Pages site from the .md files
└── .github/workflows/
    └── pages.yml                      # Builds & deploys Pages on every push
```

---

## 10. Deployment guide

### 10.1 Required software

| Software | Used for |
|----------|----------|
| **GX Works2** | Programming and downloading the Q00UJCPU PLC |
| **GT Designer3** | Designing and downloading the GOT1000 screens |
| **RT ToolBox2 / RT ToolBox3** | Programming and simulating the RV-4FR-R-SH robot |
| **Nachi FD teach pendant** | Teaching and editing the MZ07 robot program (Program No. 5) |

### 10.2 Commissioning order

1. **Hardware wiring** — power the PLC, wire sensors to `X22`/`X23`, the conveyor to `Y41`, and the PLC ↔ Nachi I/O through the MM-VC300 box per the [I/O map](#4-io-signal-map).
2. **Download the PLC program** — open the project in GX Works2, `Online → Write to PLC`, switch the CPU to `RUN`.
3. **Download the HMI screens** — GT Designer3, select the GOT1000 model, `Communication → Write to GOT`.
4. **Teach the Nachi robot** — open Program No. 5 `GAP VAT`; teach the points per the [21-step listing](robot-nachi/README.md#2-toàn-bộ-chương-trình); keep `WAIT I[I10]` at Step 3 and the `SET[O13]`/`DELAY[1]`/`RESET[O13]` block at Steps 17–19.
5. **Teach the Mitsubishi robot** — teach `P1` (Home), `P2` (Pick), `P3`…`P6` (four pallet corners **on the bottom layer**); verify `DEF PLT` using RT ToolBox simulation.
6. **Test individually** — run the conveyor alone, then each robot alone at low speed (10–20 %).
7. **Run interlocked** — verify all three interlock conditions, then run a continuous 27-part cycle (3 layers).

### 10.3 Pre-run safety checklist

- [ ] E-Stop on both controllers verified (servo power actually drops)
- [ ] No personnel inside either robot's working envelope
- [ ] Robot speed set to ≤ 20 % for the first trial run
- [ ] Sufficient pneumatic pressure for the gripper and the vacuum cup
- [ ] Confirmed that `Button Stop` (`Y86`) is wired through the relay in a fail-safe state

### 10.4 Publishing to GitHub

```bash
cd palletizing-robot-cell
git init
git add .
git commit -m "Pick & Place - Conveyor - 3x3 Palletizing cell with HMI supervision"
git branch -M main
git remote add origin https://github.com/<your-account>/palletizing-robot-cell.git
git push -u origin main
```

### 10.5 Enabling GitHub Pages

The repository ships with a workflow that builds a documentation website straight from the Markdown files — **nothing to install, and the `.md` files stay untouched**.

1. Push the code to GitHub (section 10.4).
2. Go to **Settings → Pages**.
3. Under **Source**, pick **GitHub Actions** (not “Deploy from a branch”).
4. Open the **Actions** tab and wait for *Deploy GitHub Pages* to finish (~1 min).
5. The site appears at `https://<your-account>.github.io/palletizing-robot-cell/`

Every push to `main` rebuilds the site.

**Preview locally before pushing:**

```bash
pip install markdown
python3 site/build.py _site
cd _site && python3 -m http.server 8000
# open http://localhost:8000
```

---

## 11. Results

- ✅ Programmed the Q00UJCPU PLC — 18 rungs, an 8-step self-latching sequence (`M11`…`M18`) cleanly split into an init block and a cycle loop.
- ✅ Established PLC ↔ Nachi I/O communication using the external-signal-start model (9 outputs, 1 feedback input).
- ✅ Programmed the Nachi MZ07 — the 21-step `GAP VAT` program, two-way handshaking with the PLC via `WAIT I[I10]` / `SET[O13]`.
- ✅ Programmed the Mitsubishi RV-4FR-R-SH to palletize a 3×3 matrix **3 layers** high (27 parts), with every parameter exposed as a variable at the top of the program.
- ✅ Designed a GOT1000 HMI screen with full control buttons, status lamp and part counters.
- ✅ The cell runs a closed, self-repeating cycle satisfying all three interlock conditions.

---

## 12. Notes & assumptions

This documentation was reconstructed from the original assessment report, field photographs, an operating video, **teach-pendant screenshots** and the **actual robot programs**.

| Item | Status |
|------|--------|
| I/O table `X20`–`X6C`, `Y40`–`Y89` | ✅ Taken verbatim from the original report |
| Five-step sequence & three interlock conditions | ✅ Taken verbatim from the original report |
| HMI layout (START/STOP/RESET/CTN_1/CTN_2/Lamp) | ✅ Read from the actual screen photograph |
| Robot models **MZ07** and **RV-4FR-R-SH** | ✅ Read from the nameplates and the program header |
| **Nachi robot program** — Program No. 5 "GAP VAT", 21 steps | ✅ **Transcribed from teach-pendant photographs** |
| **Mitsubishi robot program** — MELFA BASIC IV, 3 layers × 3×3 | ✅ **Actual source code supplied by the author** |
| 1-second `O13` pulse, `WAIT I[I10]`, A1/A8 accuracy levels | ✅ Read directly from the robot program |
| Exact meaning of `CTN_1` / `CTN_2` | ⚠️ Inferred — the original report says only "counter" |
| HMI device addresses (`M0`, `D10`…) | ⚠️ Proposed — not present in the original report |
| **PLC program** — 18 rungs, `M10`…`M18` step chain | ✅ **Transcribed from 9 GX Works2 screenshots** |
| Double-coil defect on `Y85` (rungs 41 & 54) | ⚠️ Found while reading the ladder ([detail & fix](docs/07-plc-ladder.md#5-phát-hiện-lỗi--double-coil-y85-rung-41-và-rung-54)) |
| `X21` used in the ladder but the I/O table says `X23` | ⚠️ Cross-check in GX Works2 |
| Conveyor `Y41` runs continuously, no sensor stop | ⚠️ Differs from the written process description ([detail](docs/07-plc-ladder.md#7-băng-tải-chạy-suốt-không-dừng-theo-cảm-biến)) |
| Bit weights of `Y81`/`Y82` that select Program No. 5 | ⚠️ Undetermined — read the controller's External Signal setup screen ([detail](docs/03-io-mapping.md#4-chọn-chương-trình-robot)) |
| Mitsubishi robot has no signal handshake with the PLC | ⚠️ Found while reading the actual source ([detail & fix](robot-mitsubishi/README.md#82-chưa-có-bắt-tay-tín-hiệu-với-plc)) |

---

## License

Source code and documentation in this repository are released under the [MIT](LICENSE) license.
Equipment photographs belong to the SHTP Training Center and are used for technical illustration only.
