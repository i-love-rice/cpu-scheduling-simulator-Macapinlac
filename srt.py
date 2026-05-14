"""
Shortest Remaining Time (SRT) Scheduling Algorithm
Preemptive variant of SJF that interrupts running process if shorter one arrives.
Minimizes average waiting time with preemption capabilities.
"""

from typing import List, Any, Dict
from base_scheduler import BaseScheduler


class SRT(BaseScheduler):
    """
    SRT Scheduler - preemptive version of SJF. At each time unit, among available
    processes, execute the one with shortest remaining time.
    
    Characteristics:
    - Preemptive (processes can be interrupted)
    - Minimizes average waiting time (optimal for preemptive)
    - More context switching than non-preemptive SJF
    - Can cause starvation of longer processes
    - Requires knowledge of burst time and dynamic recalculation
    """

    def schedule(self) -> None:
        """
        Execute SRT scheduling using time quantum approach.
        
        Algorithm:
        1. At each time unit, check all available processes
        2. Select process with shortest remaining time
        3. Execute for 1 time unit
        4. If new process arrives, re-evaluate
        5. Track context switches (process changes)
        """
        self._initialize_metrics()
        
        # Track remaining burst time for each process
        remaining_time: Dict[str, int] = {
            p.identifier: p.burst_time for p in self.processes
        }
        
        self.current_time = 0
        completed = set()
        
        while len(completed) < len(self.processes):
            # Find processes that have arrived and not completed
            available = [p for p in self.processes 
                        if p.arrival_time <= self.current_time 
                        and p.identifier not in completed]
            
            # If no process available, jump to next arrival
            if not available:
                self.current_time = min(
                    (p.arrival_time for p in self.processes 
                     if p.identifier not in completed),
                    default=self.current_time + 1
                )
                continue
            
            # Select process with shortest remaining time
            selected = min(available, key=lambda p: remaining_time[p.identifier])
            
            # Record start time if this is first execution
            if self.metrics[selected.identifier].start_time == 0:
                self.metrics[selected.identifier].start_time = self.current_time
            
            # Execute for 1 time unit
            start_time = self.current_time
            end_time = start_time + 1
            self._add_execution(selected.identifier, start_time, end_time)
            
            # Update remaining time
            remaining_time[selected.identifier] -= 1
            
            # Mark as completed if done
            if remaining_time[selected.identifier] == 0:
                completed.add(selected.identifier)
                self.metrics[selected.identifier].end_time = end_time
            
            self.current_time = end_time
        
        self._finalize_metrics()

    def __repr__(self) -> str:
        return "SRT(Shortest Remaining Time)"
