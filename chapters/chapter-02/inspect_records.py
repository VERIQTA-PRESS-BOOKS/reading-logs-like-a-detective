#!/usr/bin/env python3
"""Validate individual JSON Lines records."""
import json
import sys
from pathlib import Path

def inspect_file(path):
    count=0
    with Path(path).open(encoding="utf-8") as file:
        for number,line in enumerate(file,1):
            if not line.strip(): continue
            try: obj=json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"{path}:{number}: {e}") from e
            if not isinstance(obj,dict):
                raise ValueError(f"{path}:{number}: expected a JSON object")
            count+=1
    return count

if __name__=="__main__":
    if len(sys.argv)!=2:
        raise SystemExit("Usage: python3 inspect_records.py FILE")
    try: print(f"Valid JSON objects: {inspect_file(sys.argv[1])}")
    except (ValueError,OSError) as e: raise SystemExit(str(e)) from e
