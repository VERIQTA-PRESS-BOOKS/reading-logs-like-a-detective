# Chapter 3 — Technical validation record

**VQ-RLD-LAB-003; simulated incident VQ-INC-003.**

Executed in a local Linux environment: `evaluate_deadlines.py` returned four examined requests, 250 ms: 1 within / 3 exceeded, and 800 ms: 4 within / 0 exceeded. Duplicate and missing IDs each raised the intended ValueError. All five evidence files passed a locally generated SHA-256 baseline check. The separate database-bias file contained two matching database lines; negative search for req-8301 in the explicitly partial inventory example returned grep exit 1.

These are **synthetic representative records**, not captured production outputs. The static comparison does **not** reproduce real client timeouts, verify clock alignment, establish network behavior or prove a root cause. Additional publication checks include cross-platform reproducibility, independent technical review and SVG accessibility/print QA. The commercial manuscript remains outside this repository.
