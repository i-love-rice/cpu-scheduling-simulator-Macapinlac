"""
First-Come, First-Served (FCFS) Scheduling Algorithm
Non-preemptive algorithm that executes processes in order of arrival.
Simplest scheduling algorithm with minimal context switching.
"""

from typing import List, Any
from base_scheduler import BaseScheduler


class FCFS(BaseScheduler):
    """
    FCFS Scheduler - processes are scheduled in the order they arrive.
    
    Characteristics:
    - Non-preemptive (once a process starts, it runs to completion)
    - Simple and easy to implement
    - Can suffer from convoy effect (short processes wait for long ones)
    - Fair in the sense of arrival order
    """

    def schedule(self) -> None:
        """
        Execute FCFS scheduling.
        
        Algorithm:
        1. Sort processes by arrival time
        2. Execute each process to completion
        3. Track execution timeline and metrics
        """
        self._initialize_metrics()
        
        self.current_time = 0
        
        for process in self.processes:
            # Wait until process arrives
            if self.current_time < process.arrival_time:
                self.current_time = process.arrival_time
            
            # Execute process
            start_time = self.current_time
            end_time = start_time + process.burst_time
            
            # Record execution
            self._add_execution(process.identifier, start_time, end_time)
            
            # Update metrics
            self.metrics[process.identifier].start_time = start_time
            self.metrics[process.identifier].end_time = end_time
            
            # Advance current time
            self.current_time = end_time
        
        self._finalize_metrics()

    def __repr__(self) -> str:
        return "FCFS(First-Come, First-Served)"
