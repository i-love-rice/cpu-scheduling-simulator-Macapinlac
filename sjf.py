"""
Shortest Job First (SJF) Scheduling Algorithm
Non-preemptive algorithm that schedules the process with shortest burst time first.
Minimizes average waiting time but can starve longer processes.
"""

from typing import List, Any
from base_scheduler import BaseScheduler


class SJF(BaseScheduler):
    """
    SJF Scheduler - among available processes, execute the one with shortest burst time.
    
    Characteristics:
    - Non-preemptive (once a process starts, it runs to completion)
    - Minimizes average waiting time (optimal for non-preemptive)
    - Can cause starvation of longer processes (aging not implemented here)
    - Requires knowledge of burst time in advance (not practical)
    """

    def schedule(self) -> None:
        """
        Execute SJF scheduling.
        
        Algorithm:
        1. At each time step, among processes that have arrived, pick shortest
        2. Execute selected process to completion
        3. Repeat until all processes complete
        """
        self._initialize_metrics()
        
        self.current_time = 0
        remaining_processes = list(self.processes)
        
        while remaining_processes:
            # Find processes that have arrived by current time
            available = [p for p in remaining_processes 
                        if p.arrival_time <= self.current_time]
            
            # If no process has arrived, jump to next arrival
            if not available:
                self.current_time = min(p.arrival_time for p in remaining_processes)
                continue
            
            # Select process with shortest burst time
            selected = min(available, key=lambda p: p.burst_time)
            
            # Execute process
            start_time = self.current_time
            end_time = start_time + selected.burst_time
            
            # Record execution
            self._add_execution(selected.identifier, start_time, end_time)
            
            # Update metrics
            self.metrics[selected.identifier].start_time = start_time
            self.metrics[selected.identifier].end_time = end_time
            
            # Remove process from queue and advance time
            remaining_processes.remove(selected)
            self.current_time = end_time
        
        self._finalize_metrics()

    def __repr__(self) -> str:
        return "SJF(Shortest Job First)"
