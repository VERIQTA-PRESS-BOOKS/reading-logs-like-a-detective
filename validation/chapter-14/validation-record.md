# Chapter 14 validation record

Synthetic execution: Python compilation PASS; generator PASS; analyzer PASS; fixture regression PASS; all six SHA-256 checks PASS. Record count 14 over six sources; selected boot 13. Negative tests: wrong process instance, swapped sample order, conflicting cgroup instance, incorrect counter interface, malformed JSON and wrong exit chronology must fail. Linux OOM, oomd, ext4 and PSI behavior: documentation-verified conceptually, **not reproduced on a live Linux host**. No real application memory leak established.
