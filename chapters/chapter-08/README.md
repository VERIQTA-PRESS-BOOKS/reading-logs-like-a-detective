# Chapter 8 — Reconstructing an Execution from Incomplete Evidence

VQ-RLD-LAB-008 is a synthetic local evidence investigation. No Chapter 4 live application, real database, production network or clock synchronization is executed.

Requirements: Python 3.10+, shell, grep and sha256sum.

Run from chapters/chapter-08:

    python3 -m py_compile generate_evidence.py inspect_evidence.py logging_contract_excerpt.py
    python3 generate_evidence.py
    wc -l evidence/*.jsonl
    sha256sum evidence/*.jsonl > evidence.sha256
    mkdir -p working && cp -a evidence/. working/
    grep -nF '"request_id":"req-8819"' evidence/*.jsonl
    grep -nF '"operation_id":"reserve-8819"' evidence/*.jsonl
    python3 inspect_evidence.py evidence/
    sha256sum -c evidence.sha256

Do the independent case and fill the reconstruction register and hypothesis matrix before opening the worked solution. The offset estimate is a fabricated one-time comparison, not verified synchronization evidence.

Generator refuses overwriting evidence. Preserve evidence and reports before deliberately resetting a local run. No service recovery is applicable. The commercial manuscript is not in this repository.
