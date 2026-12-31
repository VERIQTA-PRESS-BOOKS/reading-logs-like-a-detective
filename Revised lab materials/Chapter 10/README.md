# Chapter 10: The First Error Is Not Always the Cause

Use Linux or WSL2 with Bash, Python 3.10 or later, jq and GNU coreutils.
From the extracted companion root, run `sha256sum -c SHA256SUMS`.
Open `Revised lab materials/Chapter 10/`. The evidence folder here is the
runnable copy. The six JSONL files have one object per physical line.
The publisher removed one leading formatting line from each original
JSONL file. The JSON records are unchanged.

## Recorded investigation

```bash
python3 validate_evidence.py evidence --manifest evidence.sha256
mkdir working
cp -a evidence/. working/
python3 validate_evidence.py working
sha256sum -c evidence.sha256
python3 analyze_ownership.py
```

The validator checks all eight files and each physical JSONL line before
writing a baseline. Expect 84 records across six JSONL files. The analyzer
reads working/application.jsonl and should identify four completed
8.1-second holds and six acquisition failures. Work through the chapter's
manual queries and record what each source establishes. Read orders_handler.py
as a source exhibit. The archive and baseline digests verify file integrity.

## Controlled reproduction

```bash
python3 reproduce_cascade.py
```

The supplied Python model compares holding all four connections during
the external wait with waiting before acquisition. It uses no external
services. Record your actual results in investigation-notebook.md.
Reverify the original baseline with `sha256sum -c evidence.sha256`.
