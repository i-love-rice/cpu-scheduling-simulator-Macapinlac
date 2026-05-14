"""
Base scheduler class defining the common interface for all algorithms.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Tuple, Any
from dataclasses import dataclass, field


@dataclass
class ProcessMetrics:
    """Metrics for a single process."""
    process_id: str
    arrival_time: int
    burst_time: int
    start_time: int = 0
    end_time: int = 0
    wait_time: int = 0
    turnaround_time: int = 0

    def calculate(self) -> None:
        """Calculate derived metrics."""
        self.turnaround_time = self.end_time - self.arrival_time
        self.wait_time = self.turnaround_time - self.burst_time


class BaseScheduler(ABC):
    """Abstract base class for all scheduling algorithms."""

    def __init__(self, processes: List[Any]):
        """
        Initialize scheduler.
        
        Args:
            processes: List of Process objects with identifier, arrival_time, burst_time, priority
        """
        self.processes = sorted(processes, key=lambda p: p.arrival_time)
        self.timeline: List[Tuple[str, int, int]] = []
        self.metrics: Dict[str, ProcessMetrics] = {}
        self.current_time = 0

    @abstractmethod
    def schedule(self) -> None:
        """Execute the scheduling algorithm. Must be implemented by subclasses."""
        pass

    def _add_execution(self, process_id: str, start: int, end: int) -> None:
        """Record process execution in timeline."""
        self.timeline.append((process_id, start, end))

    def _initialize_metrics(self) -> None:
        """Initialize metrics for all processes."""
        for process in self.processes:
            self.metrics[process.identifier] = ProcessMetrics(
                process_id=process.identifier,
                arrival_time=process.arrival_time,
                burst_time=process.burst_time,
            )

    def _finalize_metrics(self) -> None:
        """Calculate final metrics for all processes."""
        for metric in self.metrics.values():
            metric.calculate()

    def get_timeline(self) -> List[Tuple[str, int, int]]:
        """Return execution timeline (process_id, start_time, end_time)."""
        return self.timeline

    def get_metrics(self) -> Dict[str, Dict[str, Any]]:
        """Return detailed metrics for each process."""
        return {
            proc_id: {
                "arrival": metric.arrival_time,
                "burst": metric.burst_time,
                "start": metric.start_time,
                "end": metric.end_time,
                "wait": metric.wait_time,
                "tat": metric.turnaround_time,
            }
            for proc_id, metric in self.metrics.items()
        }

    def get_statistics(self) -> Dict[str, float]:
        """Return aggregate statistics."""
        if not self.metrics:
            return {"avg_wait": 0, "avg_tat": 0, "total_time": 0}

        wait_times = [m.wait_time for m in self.metrics.values()]
        tat_times = [m.turnaround_time for m in self.metrics.values()]
        total_time = max((m.end_time for m in self.metrics.values()), default=0)

        return {
            "avg_wait": sum(wait_times) / len(wait_times) if wait_times else 0,
            "avg_tat": sum(tat_times) / len(tat_times) if tat_times else 0,
            "total_time": total_time,
        }
