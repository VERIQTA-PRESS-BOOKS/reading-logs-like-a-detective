# Chapter 2: The Anatomy of a Log

Extract the companion and open this folder in a Linux or WSL2 terminal with
Python 3.10 or later. Use the supplied scripts rather than copying the PDF's
program listings. No database, containers or cloud account is needed.

Run these commands in this folder:

```bash
bash check-evidence.sh &&
  sha256sum evidence/* > evidence.sha256 &&
  mkdir -p working &&
  cp -a evidence/. working/ &&
  sha256sum -c evidence.sha256
```

Expect four OK results. If the input check fails, start with a clean unzip.
Keep the local checksum baseline. Do not regenerate it to clear a mismatch.

```bash
wc -l working/*.jsonl
python3 inspect_records.py working/application.jsonl
python3 inspect_records.py working/collected.jsonl
python3 compare_evidence.py working/application.jsonl working/collected.jsonl
```

Expect six records per JSONL file, six candidate matches and zero unresolved
keys. The differences reported by the comparison are differences between
timestamps, not verified collection latencies. Use evidence-register.md and
investigation.md to complete the written exercise. Verify the original
evidence again with `sha256sum -c evidence.sha256` after the exercise.

Run `python3 measure_duration.py` for the optional clock demonstration.
The independent case and the multiline challenge use the examples in the book.
