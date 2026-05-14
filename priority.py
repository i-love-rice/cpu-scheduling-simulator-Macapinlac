"""
Priority Scheduling Algorithm
Schedules processes based on assigned priority values.
Supports both preemptive and non-preemptive modes.
"""

from typing import List, Any
from base_scheduler import BaseScheduler


class PriorityScheduling(BaseScheduler):
    """
    Priority Scheduler - processes are scheduled based on priority values.
    Lower priority value = higher priority (more important).
    
    Characteristics:
    - Can be preemptive or non-preemptive (configurable)
    - Ensures important processes get CPU first
    - Can cause starvation of low-priority processes (aging not implemented)
    - Requires manual priority assignment
    """

    def __init__(self, processes: List[Any], preemptive: bool = False):
        """
        Initialize Priority scheduler.
        
        Args:
            processes: List of Process objects with priority field
            preemptive: If True, higher priority arriving process interrupts current
        """
        super().__init__(processes)
        self.preemptive = preemptive

    def schedule(self) -> None:
        """
        Execute Priority scheduling.
        
        Non-preemptive mode:
            1. At each point, select highest priority process among arrived
            2. Execute to completion
            3. Repeat until all complete
        
        Preemptive mode:
            1. Execute current process
            2. If higher priority process arrives, switch
            3. Resume lower priority after higher completes
        """
        self._initialize_metrics()
        
        if self.preemptive:
            self._schedule_preemptive()
        else:
            self._schedule_non_preemptive()

    def _schedule_non_preemptive(self) -> None:
        """Non-preemptive priority scheduling."""
        self.current_time = 0
        remaining_processes = list(self.processes)
        
        while remaining_processes:
            # Find arrived processes
            available = [p for p in remaining_processes 
                        if p.arrival_time <= self.current_time]
            
            # If none arrived, jump to next arrival
            if not available:
                self.current_time = min(p.arrival_time for p in remaining_processes)
                continue
            
            # Select highest priority (lowest priority value)
            selected = min(available, key=lambda p: p.priority)
            
            # Execute to completion
            start_time = self.current_time
            end_time = start_time + selected.burst_time
            
            # Record execution
            self._add_execution(selected.identifier, start_time, end_time)
            
            # Update metrics
            self.metrics[selected.identifier].start_time = start_time
            self.metrics[selected.identifier].end_time = end_time
            
            # Remove and advance time
            remaining_processes.remove(selected)
            self.current_time = end_time
        
        self._finalize_metrics()

    def _schedule_preemptive(self) -> None:
        """Preemptive priority scheduling with time quantum."""
        from typing import Dict
        
        # Track remaining burst time
        remaining_time: Dict[str, int] = {
            p.identifier: p.burst_time for p in self.processes
        }
        
        self.current_time = 0
        completed = set()
        
        while len(completed) < len(self.processes):
            # Find available processes
            available = [p for p in self.processes 
                        if p.arrival_time <= self.current_time 
                        and p.identifier not in completed]
            
            # If none available, jump to next arrival
            if not available:
                self.current_time = min(
                    (p.arrival_time for p in self.processes 
                     if p.identifier not in completed),
                    default=self.current_time + 1
                )
                continue
            
            # Select highest priority
            selected = min(available, key=lambda p: p.priority)
            
            # Record start time on first execution
            if self.metrics[selected.identifier].start_time == 0:
                self.metrics[selected.identifier].start_time = self.current_time
            
            # Execute for 1 time unit
            start_time = self.current_time
            end_time = start_time + 1
            self._add_execution(selected.identifier, start_time, end_time)
            
            # Update remaining time
            remaining_time[selected.identifier] -= 1
            
            # Mark as complete if done
            if remaining_time[selected.identifier] == 0:
                completed.add(selected.identifier)
                self.metrics[selected.identifier].end_time = end_time
            
            self.current_time = end_time
        
        self._finalize_metrics()

    def __repr__(self) -> str:
        mode = "Preemptive" if self.preemptive else "Non-preemptive"
        return f"PriorityScheduling({mode})"
