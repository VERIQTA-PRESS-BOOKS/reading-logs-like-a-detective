# Chapter 22

Extract READING-LOGS-CHAPTER-22-READER-EVIDENCE.zip into a fresh folder.
Extract each of its four case archives in that folder.

From each case directory, run:

    (cd evidence && sha256sum -c ../evidence.sha256) || exit 1
    mkdir -p working notes reports
    cp -a evidence/. working/

Use the working copies for analysis. Treat captured transcripts as records.
In case-004, use the packaged Python script after completing the manual
worksheet. To rerun a case, use a fresh extraction and retain the old report.
