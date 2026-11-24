# Chapter 1 — Every Log Tells a Story, but Not Always the Truth

**VERIQTA PRESS · Reading Logs Like a Detective · VQ-RLD-LAB-001**

These five records are **synthetic instructional evidence**, not a real VERIQTA production incident. The dataset intentionally cannot establish a unique root cause.

## Reproduce the exercise

```bash
git clone https://github.com/VERIQTA-PRESS-BOOKS/reading-logs-like-a-detective.git
cd reading-logs-like-a-detective/chapters/chapter-01
ls -1 evidence/
mkdir -p working
cp evidence/*.log evidence/service-context.txt working/
sha256sum evidence/*.log evidence/service-context.txt > evidence.sha256
grep 'req-2038' working/application.log
grep 'ERROR' working/application.log
grep 'status=504' working/nginx-access.log
cat working/inventory-service.log
grep -E 'req-2041|req-2044|req-2047' working/inventory-service.log
echo $?
sha256sum -c evidence.sha256
```

The unmatched inventory-ID search is expected to return **exit status 1**; the manifest verification should report **OK** for each original evidence file.

Read [investigation.md](investigation.md) and complete [evidence-register.md](evidence-register.md) before opening the worked solution. No Docker, Kubernetes, PostgreSQL, NGINX or paid cloud service is needed for this lab.

The `examples/` folder contains separate illustrative logs and a runnable Python test-double illustration. The five editable figures are in `../../diagrams/chapter-01/`. Technical limits are recorded in `../../validation/chapter-01/validation-record.md`.

**This public-facing companion does not include the commercial manuscript.**
