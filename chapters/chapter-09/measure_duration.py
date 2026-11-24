#!/usr/bin/env python3
"""Demonstrate local monotonic elapsed measurement, not a benchmark."""
import time
from datetime import datetime,timezone

def measured(call):
    start_wall=datetime.now(timezone.utc)
    start_ns=time.monotonic_ns()
    try:
        return call()
    finally:
        end_ns=time.monotonic_ns()
        end_wall=datetime.now(timezone.utc)
        print('started_at='+start_wall.isoformat())
        print('finished_at='+end_wall.isoformat())
        print(f'elapsed_ms={(end_ns-start_ns)/1_000_000:.3f}')

def example():
    time.sleep(0.05)
    return 'completed'

if __name__=='__main__':
    print(measured(example))
