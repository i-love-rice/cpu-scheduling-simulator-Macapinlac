#!/usr/bin/env python3
"""
CPU Scheduling Algorithms Simulator
Main CLI orchestrator for process scheduling simulation.
"""

import sys
from typing import List, Dict, Any
from dataclasses import dataclass, field
from io import StringIO
import re

from fcfs import FCFS
from sjf import SJF
from srt import SRT
from rr import RoundRobin
from priority import PriorityScheduling


@dataclass
class Process:
    """Represents a process to be scheduled."""
    identifier: str
    arrival_time: int
    burst_time: int
    priority: int = 0

    def __hash__(self):
        return hash(self.identifier)


class SchedulingSimulator:
    """Main simulator orchestrating the scheduling process."""

    ALGORITHMS = {
        "1": ("FCFS", FCFS),
        "2": ("SJF", SJF),
        "3": ("SRT", SRT),
        "4": ("RR", RoundRobin),
        "5": ("Priority (Non-preemptive)", PriorityScheduling),
        "6": ("Priority with Round Robin", RoundRobin),  # Uses RR with priority
    }

    def __init__(self):
        self.processes: List[Process] = []
        self.algorithm_choice: str = ""
        self.quantum: int = 0

    def input_phase(self) -> None:
        """Accept user input for processes and scheduling parameters."""
        print("\n" + "="*60)
        print("CPU SCHEDULING ALGORITHMS SIMULATOR")
        print("="*60 + "\n")

        # Number of processes
        while True:
            try:
                num_processes = int(input("Enter number of processes (minimum 3): "))
                if num_processes < 3:
                    print("❌ Minimum 3 processes required.")
                    continue
                break
            except ValueError:
                print("❌ Invalid input. Please enter a number.")

        # Input each process
        print(f"\nEnter details for {num_processes} processes:\n")
        for i in range(num_processes):
            print(f"Process {i + 1}:")
            identifier = input("  Process identifier (e.g., P1, P2): ").strip()
            
            try:
                arrival_time = int(input("  Arrival Time: "))
                burst_time = int(input("  Burst Time: "))
                priority = int(input("  Priority (0 for N/A, 1=highest, 10=lowest): "))
            except ValueError:
                print("❌ Invalid input. Using defaults.")
                arrival_time, burst_time, priority = 0, 1, 0

            self.processes.append(
                Process(identifier, arrival_time, burst_time, priority)
            )
            print()

        # Algorithm selection
        self._display_algorithm_menu()
        self.algorithm_choice = input("Select algorithm (1-6): ").strip()

        # Time Quantum for algorithms that need it
        if self.algorithm_choice in ["4", "6"]:
            while True:
                try:
                    self.quantum = int(input("Enter Time Quantum: "))
                    if self.quantum <= 0:
                        print("❌ Time Quantum must be positive.")
                        continue
                    break
                except ValueError:
                    print("❌ Invalid input.")

    def _display_algorithm_menu(self) -> None:
        """Display available scheduling algorithms."""
        print("\nAvailable Scheduling Algorithms:")
        print("-" * 40)
        for key, (name, _) in self.ALGORITHMS.items():
            preemptive = "✓ Preemptive" if key in ["3", "4", "6"] else "  Non-preemptive"
            print(f"{key}. {name:<30} {preemptive}")
        print()

    def simulate(self) -> None:
        """Execute the scheduling simulation."""
        if self.algorithm_choice not in self.ALGORITHMS:
            print("❌ Invalid algorithm selection.")
            return

        algo_name, algo_class = self.ALGORITHMS[self.algorithm_choice]

        print(f"\n{'='*60}")
        print(f"Running {algo_name} Algorithm")
        print("="*60 + "\n")

        # Instantiate and run algorithm
        if self.algorithm_choice == "6":  # Priority with RR
            scheduler = algo_class(
                processes=self.processes,
                quantum=self.quantum,
                use_priority=True
            )
        elif self.algorithm_choice == "4":  # Round Robin
            scheduler = algo_class(processes=self.processes, quantum=self.quantum)
        elif self.algorithm_choice == "5":  # Priority (non-preemptive)
            scheduler = PriorityScheduling(
                processes=self.processes, preemptive=False
            )
        else:
            scheduler = algo_class(processes=self.processes)

        scheduler.schedule()
        self._display_results(scheduler)

    def _display_results(self, scheduler) -> None:
        """Generate and display comprehensive output."""
        print("\n" + "="*60)
        print("EXECUTION TIMELINE (Gantt Chart)")
        print("="*60)
        self._print_gantt_chart(scheduler)

        print("\n" + "="*60)
        print("PROCESS SUMMARY")
        print("="*60)
        self._print_summary_table(scheduler)

        print("\n" + "="*60)
        print("STATISTICS")
        print("="*60)
        self._print_statistics(scheduler)

    def _print_gantt_chart(self, scheduler) -> None:
        """Print Gantt chart as horizontal bars against a timeline."""
        timeline = scheduler.get_timeline()
        if not timeline:
            print("No execution timeline available.")
            return

        SCALE = 3          # terminal chars per time unit
        LABEL_W = 6        # left-side label column width

        total_time = timeline[-1][2]

        # Collect unique process IDs in first-seen order
        seen = []
        for process_id, _, _ in timeline:
            if process_id not in seen:
                seen.append(process_id)

        print()
        # ── header ──────────────────────────────────────────────────
        ruler_nums = " " * LABEL_W
        ruler_tick = " " * LABEL_W
        for t in range(0, total_time + 1):
            col = t * SCALE
            label = str(t)
            # place the number at the right tick position
            if t == 0:
                ruler_nums += label.ljust(SCALE)
            elif t == total_time:
                ruler_nums += label.rjust(len(label))
            else:
                ruler_nums += label.center(SCALE)
            if t < total_time:
                ruler_tick += "┼" + "─" * (SCALE - 1)
        ruler_tick += "┤"

        print(ruler_nums)
        print(ruler_tick)

        # ── one row per process ──────────────────────────────────────
        bar_width = total_time * SCALE  # total bar canvas width

        for pid in seen:
            # Build a canvas of spaces, then stamp each segment
            canvas = [" "] * bar_width

            for process_id, start, end in timeline:
                if process_id != pid:
                    continue
                s = start * SCALE
                e = end * SCALE
                seg_len = e - s
                if seg_len <= 0:
                    continue
                # fill interior
                label = f" {pid} "
                # repeat label to fill segment, then trim
                fill = (label * ((seg_len // len(label)) + 2))[:seg_len]
                # left/right borders
                fill = "▐" + fill[1:-1] + "▌"
                for i, ch in enumerate(fill):
                    if s + i < bar_width:
                        canvas[s + i] = ch

            label_str = pid.rjust(LABEL_W - 1) + " "
            print(label_str + "".join(canvas))

        # ── bottom border ────────────────────────────────────────────
        bottom = " " * LABEL_W
        for t in range(total_time):
            bottom += "┴" + "─" * (SCALE - 1)
        bottom += "┘"
        print(bottom)



    def _print_summary_table(self, scheduler) -> None:
        """Print detailed summary table."""
        metrics = scheduler.get_metrics()

        print(
            f"\n{'Process':<10} {'Arrival':<10} {'Burst':<10} "
            f"{'Start':<10} {'End':<10} {'Wait':<10} {'TAT':<10}"
        )
        print("-" * 70)

        for proc_id, data in metrics.items():
            print(
                f"{proc_id:<10} {data['arrival']:<10} {data['burst']:<10} "
                f"{data['start']:<10} {data['end']:<10} {data['wait']:<10} "
                f"{data['tat']:<10}"
            )

    def _print_statistics(self, scheduler) -> None:
        """Print aggregate statistics."""
        stats = scheduler.get_statistics()

        print(f"\nAverage Waiting Time (AWT):      {stats['avg_wait']:.2f} units")
        print(f"Average Turnaround Time (TAT):   {stats['avg_tat']:.2f} units")
        print(f"Total Execution Time:            {stats['total_time']} units")

    def run(self) -> None:
        """Main execution flow."""
        try:
            while True:
                self.input_phase()
                self.simulate()
                print("\n✅ Simulation completed successfully!\n")

                print("-" * 40)
                again = input("Run another simulation? (y/n): ").strip().lower()
                print()
                if again != "y":
                    break

                # Reset state for next run
                self.processes = []
                self.algorithm_choice = None
                self.quantum = 2

            print("👋 Goodbye!")
        except KeyboardInterrupt:
            print("\n\n❌ Simulation interrupted by user.")
            sys.exit(1)
        except Exception as e:
            print(f"\n❌ Error: {e}")
            sys.exit(1)


def main():
    """Entry point."""
    simulator = SchedulingSimulator()
    simulator.run()


if __name__ == "__main__":
    main()
    input("\nPress Enter to exit...")
