# Chapter 5 — Finding Logs When Nobody Knows Where They Are

**VQ-RLD-LAB-005** is a free, self-contained **synthetic** evidence-discovery exercise. The mixed legacy application files and separately constructed NGINX stdout extract are NOT recordings of a live Chapter 4 deployment.

Requirements: Python 3, Bash-compatible shell, find, grep, gzip and sha256sum.

```bash
cd chapters/chapter-05
python3 build_evidence.py
find evidence -type f -print
find evidence -type f -exec sha256sum {} + > evidence.sha256
mkdir -p working
cp -a evidence working/
```

Before searching for req-8507, establish the **event-time coverage of each source** from the actual records, not file modification timestamps. Note sources not examined; identify why filtered-search.txt is incomplete.

```bash
grep 'req-8507' evidence/host/var/log/veriqta/orders-api.log
echo $?
gzip -cd evidence/host/var/log/veriqta/orders-api.log.2.gz | grep 'req-8507'
sha256sum -c evidence.sha256
```

Do not suppress permission errors, escalate privileges without authorization, or confuse fabricated agreement between synthetic sources with independently collected corroboration. Complete the evidence register before opening the worked solution.
