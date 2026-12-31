# Chapter 3: Stop Guessing. Start Investigating.

Extract the companion ZIP and open this chapter folder in a Linux or WSL2
terminal. Use Python 3.10 or newer, jq and standard GNU shell utilities.
This exercise uses static evidence and a local Python model. It does not
require a database, containers or services.

Verify the release with SHA256SUMS at the root of the extracted companion.
Then run these commands from the Chapter 03 folder:

```bash
bash check-evidence.sh &&
  sha256sum evidence/* > evidence.sha256 &&
  mkdir -p working &&
  cp -a evidence/. working/ &&
  sha256sum -c evidence.sha256
```

Expect seven OK results. If the file check fails, return to a clean unzip.
Keep the baseline. Do not replace it to clear a failed check.

Use the book's jq commands with the files under working/. Use
`nl -ba working/orders_handler.py` to inspect the supplied handler.
Run the supplied `python3 reproduce_pool.py` from this folder. The final
line should say "All reproduction assertions passed." Do not execute scripts
recovered from untrusted incident evidence.

Use the notebook, evidence register and report worksheets in this folder.
When finished, run `sha256sum -c evidence.sha256` and confirm seven OK
results. The independent case and advanced challenge use the printed records.
Commands shown against other hosts or named clusters are recorded examples
or illustrations and are not required to complete this lab.
