# Chapter 3 — Stop Guessing. Start Investigating.

**VERIQTA PRESS · VQ-RLD-LAB-003**

This package contains **synthetic** evidence and no commercial manuscript or real incident data.

## Run
```bash
cd chapters/chapter-03
mkdir -p working
cp evidence/*.log evidence/runtime-config.txt working/
sha256sum evidence/*.log evidence/runtime-config.txt > evidence.sha256
python3 evaluate_deadlines.py
sha256sum -c evidence.sha256
```
Expected:
```
Requests examined: 4
deadline_ms=250 within=1 exceeded=3
deadline_ms=800 within=4 exceeded=0
```
The script models dependency-side durations against hypothetical caller deadlines. This **does not reproduce actual client timeout behavior** or establish a root cause. The separate examples/ files with IDs req-8301/req-8304 illustrate search bias and missing records, not incident VQ-INC-003.

Read investigation.md, evidence-register.md and hypothesis-register.md before opening the worked solution in ../../solutions/chapter-03/. Four editable SVGs are at ../../diagrams/chapter-03/.
