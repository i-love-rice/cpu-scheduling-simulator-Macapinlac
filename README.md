# CPU Scheduling Algorithms Simulator

A command-line simulator that models how an operating system schedules CPU processes. Enter your processes, pick an algorithm, and instantly see a Gantt chart, per-process summary, and performance statistics.

---

## Algorithms Included

| # | Algorithm | Type |
|---|-----------|------|
| 1 | First Come First Served (FCFS) | Non-preemptive |
| 2 | Shortest Job First (SJF) | Non-preemptive |
| 3 | Shortest Remaining Time (SRT) | Preemptive |
| 4 | Round Robin (RR) | Preemptive |
| 5 | Priority Scheduling | Non-preemptive |
| 6 | Priority with Round Robin | Preemptive |

---

## Requirements

- Python 3.7 or higher
- No external dependencies — uses the standard library only

Verify your Python version:
```bash
python --version
```

Install dependencies (none required, but included for completeness):
```bash
pip install -r requirements.txt
```

---

## Usage

### Run from source

```bash
python main.py
```

### Run the executable (Windows)

Double-click `scheduler.exe`, or launch it from a terminal:

```bash
scheduler.exe
```

The window stays open after the simulation finishes. Press **Enter** to close it.

---

## How It Works

1. Enter the number of processes (minimum 3).
2. For each process, provide:
   - **Identifier** — e.g. `P1`, `P2`
   - **Arrival Time** — when the process enters the ready queue
   - **Burst Time** — how long it needs the CPU
   - **Priority** — `0` if not applicable; `1` = highest, `10` = lowest
3. Select a scheduling algorithm.
4. If using Round Robin or Priority with RR, enter a **Time Quantum**.
5. The simulator outputs:
   - **Gantt Chart** — horizontal bars showing each process against a timeline
   - **Process Summary** — arrival, burst, start, end, wait, and turnaround times per process
   - **Statistics** — average waiting time, average turnaround time, total execution time

After each run, you are asked whether to run another simulation. Enter `y` to start over with new inputs, or `n` to exit — no need to reopen the program.

---

## Output Example

```
============================================================
EXECUTION TIMELINE (Gantt Chart)
============================================================

      0   1  2  3  4  5  6
      ┼──┼──┼──┼──┼──┼──┤
   P1 ▐P1  ▌
   P2       ▐P▌
   P3          ▐P3  P3 ▌
      ┴──┴──┴──┴──┴──┴──┘

============================================================
PROCESS SUMMARY
============================================================
Process    Arrival    Burst      Start      End        Wait       TAT
----------------------------------------------------------------------
P1         0          2          0          2          0          2
P2         2          1          2          3          0          1
P3         3          3          3          6          0          3

============================================================
STATISTICS
============================================================
Average Waiting Time (AWT):      0.00 units
Average Turnaround Time (TAT):   2.00 units
Total Execution Time:            6 units
```

---

## Project Structure

```
.
├── main.py              # Entry point and CLI orchestrator
├── base_scheduler.py    # Abstract base class for all schedulers
├── fcfs.py              # First Come First Served
├── sjf.py               # Shortest Job First
├── srt.py               # Shortest Remaining Time
├── rr.py                # Round Robin & Priority with RR
├── priority.py          # Priority Scheduling
└── requirements.txt     # Dependency list (standard library only)
```
