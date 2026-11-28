# femTomas: Tomasulo Out-of-Order Processor Simulator

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52?logo=qt&logoColor=white)
![Architecture](https://img.shields.io/badge/ISA-16--bit%20RISC-blueviolet)

An interactive **Tomasulo out-of-order (OoO) execution simulator** for a 16-bit RISC processor, featuring a decoupled, headless simulation engine (`core/`) and a cycle-accurate **PyQt6** visualization suite (`gui/`).

## Live Demo (`tests/prog3.asm`: RAW Chain & Load-Store Aliasing)

### Mid-Execution (Cycle 10: Active Reservation Stations, Register Renaming & CDB Write)
*Blue = busy reservation stations (`LOA2` stalled on `STO1` address-5 alias), Green = newly written register (`R1 = 0x000A`), Yellow = registers waiting on `Qi` tags (`ADD1`, `ADD2`).*

![femTomas Mid-Execution GUI](assets/femtomas_gui.png)

### Completion (Cycle 25: Resolved Load-Store Hazard, Final Memory & IPC Metrics)
*`LOAD R4, 5(R0)` stalls until `STORE R3, 5(R0)` writes at Cycle 15, then reads `0x000A` cleanly.*

![femTomas Completion GUI](assets/femtomas_complete.png)

---

## Key Features

- **Full Tomasulo Pipeline (`core/processor.py`):** Single-issue out-of-order engine executing stages in reverse pipeline order (`Write -> Execute -> Issue`) each cycle so broadcasts commit cleanly for cycle $N+1$.
- **7 Functional Unit Types / 14 Reservation Stations (`core/functional_units.py`):** Configurable latencies and station counts covering memory, control flow, and ALU execution.
- **Register Renaming & Hazard Resolution:** 8× 16-bit registers (`R0` hardwired to `0`, `R1–R7`) with `Qi` tag tables preventing WAW overwrites, oldest-first single Common Data Bus (CDB) arbitration, and load-store memory-aliasing stalls.
- **Branch Prediction & Misprediction Recovery:** Static predict-not-taken `BEQ` handling with selective flushing of younger unstarted speculative instructions and tag restoration.
- **Strict Core–UI Decoupling:** `core/` has zero `PyQt6` imports and runs headlessly (`Processor.step()`, `Processor.run_to_completion()`). The GUI renders exclusively from deep-copied `ProcessorSnapshot` objects to prevent UI-side state mutation.
- **Live Architectural Metrics:** Tracks total cycles, instructions completed, IPC, branch count, mispredictions, and misprediction rate.

---

## Hardware Configuration & Supported ISA

| Functional Unit | Reservation Stations | Execution Latency (Cycles) | Instructions |
| :--- | :---: | :---: | :--- |
| `LOAD` | 2 (`LOA1–LOA2`) | 8 (2 addr + 6 mem) | `LOAD` |
| `STORE` | 2 (`STO1–STO2`) | 8 (2 addr + 6 mem) | `STORE` |
| `BEQ` | 2 (`BEQ1–BEQ2`) | 1 | `BEQ` |
| `CALL_RET` | 1 (`CAL1`) | 1 | `CALL`, `RET` |
| `ADD_SUB` | 4 (`ADD1–ADD4`) | 2 | `ADD`, `SUB` |
| `AND` | 2 (`AND1–AND2`) | 1 | `AND` |
| `MUL` | 1 (`MUL1`) | 8 | `MUL` |

The two-pass assembly parser (`core/isa.py`) supports labels, `#`/`;` comments, `offset(rB)` memory operands, and line-numbered syntax diagnostics (`ParseError`).

---

## Architecture

```text
femTomas/
├── main.py                  # Entry point launching the PyQt6 application
├── core/                    # Headless simulation engine (zero GUI imports)
│   ├── isa.py               # 9-opcode ISA enum, Instruction dataclass, 2-pass parser
│   ├── functional_units.py  # Frozen FUConfig definitions & HW_CONFIG table
│   ├── reservation.py       # RSEntry dataclass (Vj, Vk, Qj, Qk, store tags, timers)
│   ├── registers.py         # RegisterFile (R0–R7) & Qi renaming tags
│   ├── memory.py            # Sparse 16-bit word-addressable Memory
│   ├── metrics.py           # IPC & branch misprediction counters
│   └── processor.py         # Processor engine, TimingRecord, ProcessorSnapshot
├── gui/                     # PyQt6 visualization panels (1400x900 main window)
│   ├── app.py               # QMainWindow orchestrator & 200 ms QTimer run-loop
│   ├── input_panel.py       # Assembly & initial memory editor
│   ├── control_panel.py     # Step / Run / Pause / Reset controls
│   ├── timing_table.py      # Issue / Exec Start / Exec End / Write timing view
│   ├── rs_panel.py          # Live reservation-station occupancy table
│   ├── reg_panel.py         # Register values & Qi tag table
│   ├── mem_panel.py         # Sparse memory state inspector
│   └── metrics_panel.py     # Live IPC & misprediction dashboard
└── tests/                   # Sample assembly programs & memory fixtures
    ├── prog1.asm            # Full 9-instruction ISA smoke test
    ├── prog2.asm            # Countdown loop exercising BEQ misprediction recovery
    ├── prog3.asm            # Deep RAW chain + load-store address aliasing test
    └── data/                # Initial memory files (prog1_mem.txt – prog3_mem.txt)
```

---

## Quickstart

```bash
git clone https://github.com/hassanashr/femTomas.git
cd femTomas
pip install -r requirements.txt
python main.py
```

Load any sample program from `tests/` (paired with its memory file in `tests/data/`) via the input panel, then use **Step** for cycle-by-cycle inspection or **Run** to execute to completion.
