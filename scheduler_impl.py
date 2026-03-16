#!/usr/bin/env python3
"""Job scheduler with cron expressions, priorities, and dependencies."""
import time, threading, heapq, sys, re

class CronExpr:
    def __init__(self, expr):
        parts=expr.split(); assert len(parts)==5
        self.minute,self.hour,self.dom,self.month,self.dow=parts
    def matches(self, t):
        return (self._match(self.minute,t.tm_min) and self._match(self.hour,t.tm_hour) and
                self._match(self.dom,t.tm_mday) and self._match(self.month,t.tm_mon) and
                self._match(self.dow,t.tm_wday))
    def _match(self, field, value):
        if field=="*": return True
        if field.isdigit(): return int(field)==value
        if "/" in field: _,step=field.split("/"); return value%int(step)==0
        if "," in field: return value in [int(x) for x in field.split(",")]
        if "-" in field: lo,hi=field.split("-"); return int(lo)<=value<=int(hi)
        return False

class Job:
    def __init__(self, name, fn, schedule=None, priority=0, deps=None):
        self.name=name;self.fn=fn;self.schedule=CronExpr(schedule) if schedule else None
        self.priority=priority;self.deps=deps or [];self.last_run=0;self.run_count=0;self.status="idle"

class Scheduler:
    def __init__(self): self.jobs={}
    def add(self, name, fn, schedule=None, priority=0, deps=None):
        self.jobs[name]=Job(name,fn,schedule,priority,deps)
    def run_due(self):
        t=time.localtime(); ran=[]
        ready=sorted([j for j in self.jobs.values() if j.schedule and j.schedule.matches(t)],
                     key=lambda j:-j.priority)
        for job in ready:
            if all(self.jobs[d].status=="done" for d in job.deps):
                job.status="running"; job.fn(); job.status="done"
                job.run_count+=1; job.last_run=time.time(); ran.append(job.name)
        return ran
    def run_job(self, name):
        job=self.jobs[name]; job.fn(); job.run_count+=1; job.status="done"

if __name__ == "__main__":
    s=Scheduler(); log=[]
    s.add("backup",lambda:log.append("backup ran"),schedule="* * * * *",priority=1)
    s.add("cleanup",lambda:log.append("cleanup ran"),schedule="* * * * *",priority=2)
    s.add("report",lambda:log.append("report ran"),schedule="* * * * *",deps=["cleanup"])
    ran=s.run_due()
    print(f"Ran: {ran}")
    print(f"Log: {log}")
