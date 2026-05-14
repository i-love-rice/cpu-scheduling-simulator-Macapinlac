"""
Round Robin (RR) Scheduling Algorithm
Preemptive algorithm that gives each process a fixed time quantum.
Fair and responsive with moderate context switching overhead.
"""

from typing import List, Any, Dict, Deque
from collections import deque
from base_scheduler import BaseScheduler


class RoundRobin(BaseScheduler):
    """
    RR Scheduler - each process gets a time quantum. If not completed in that time,
    it goes to the back of the queue. Can optionally prioritize based on priority values.
    
    Characteristics:
    - Preemptive (processes get interrupted after time quantum)
    - Fair distribution of CPU time
    - Responsive (no process waits too long)
    - Context switching overhead (depends on quantum size)
    - Works with or without priority (when use_priority=True)
    """

    def __init__(self, processes: List[Any], quantum: int, use_priority: bool = False):
        """
        Initialize RR scheduler.
        
        Args:
            processes: List of Process objects
            quantum: Time quantum for each process
            use_priority: If True, sort ready queue by priority
        """
        super().__init__(processes)
        self.quantum = quantum
        self.use_priority = use_priority

    def schedule(self) -> None:
        """
        Execute Round Robin scheduling.
        
        Algorithm:
        1. Maintain ready queue of arrived processes
        2. Dequeue front process, execute for min(quantum, remaining_time)
        3. If not completed, enqueue back; otherwise mark completed
        4. Repeat until all processes complete
        """
        self._initialize_metrics()
        
        # Track remaining burst time
        remaining_time: Dict[str, int] = {
            p.identifier: p.burst_time for p in self.processes
        }
        
        self.current_time = 0
        ready_queue: Deque[Any] = deque()
        all_enqueued = set()
        completed = set()
        
        while len(completed) < len(self.processes):
            # Enqueue all newly arrived processes
            for process in self.processes:
                if (process.arrival_time <= self.current_time 
                    and process.identifier not in all_enqueued):
                    ready_queue.append(process)
                    all_enqueued.add(process.identifier)
            
            # If queue empty, jump to next arrival
            if not ready_queue:
                next_arrival = min(
                    (p.arrival_time for p in self.processes 
                     if p.identifier not in all_enqueued),
                    default=self.current_time + 1
                )
                self.current_time = next_arrival
                continue
            
            # Sort by priority if enabled (lower priority value = higher priority)
            if self.use_priority:
                ready_queue_list = list(ready_queue)
                ready_queue_list.sort(key=lambda p: p.priority)
                ready_queue = deque(ready_queue_list)
            
            # Get front process
            current_process = ready_queue.popleft()
            
            # Record start time if first execution
            if self.metrics[current_process.identifier].start_time == 0:
                self.metrics[current_process.identifier].start_time = self.current_time
            
            # Execute for min(quantum, remaining_time)
            execution_time = min(self.quantum, remaining_time[current_process.identifier])
            start_time = self.current_time
            end_time = start_time + execution_time
            
            # Record execution
            self._add_execution(current_process.identifier, start_time, end_time)
            
            # Update remaining time
            remaining_time[current_process.identifier] -= execution_time
            
            # If not complete, re-enqueue; otherwise mark complete
            if remaining_time[current_process.identifier] > 0:
                ready_queue.append(current_process)
            else:
                completed.add(current_process.identifier)
                self.metrics[current_process.identifier].end_time = end_time
            
            self.current_time = end_time
        
        self._finalize_metrics()

    def __repr__(self) -> str:
        mode = " (Priority)" if self.use_priority else ""
        return f"RoundRobin(quantum={self.quantum}){mode}"
