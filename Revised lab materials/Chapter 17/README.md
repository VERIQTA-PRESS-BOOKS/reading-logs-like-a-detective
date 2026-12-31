# Chapter 17: The Failure Between Two Healthy Services

Verify the root companion manifest with `sha256sum -c SHA256SUMS`.
Use Bash, GNU coreutils/findutils, Docker Engine with Compose, Python 3,
jq, curl, OpenSSL and ss on an authorized disposable Linux VM.

## Live network boundaries

Open the extracted Chapter 04 directory and use its README to start a
unique local Compose project. Discover the gateway with
`bash validation/lab-scope.sh --url` and run the smoke test. From that
same shell, run
`bash "../Chapter 17/collect-network-evidence.sh" --local-lab-only`.
The collector resolves the Chapter 4 sibling directory, uses its scope
check and runs disposable probes using the running Orders API image.
Inspect status.tsv and verify SHA256SUMS in the printed directory.
Expected probe outcomes are 0, 2, 3 and 0. Rerun the Chapter 4 smoke test.

## Local TLS identity

Use the supplied server.ext and the chapter's OpenSSL commands in a new
private temporary folder. Use an available loopback port, 18443 in the
printed example. Expect curl exit 60 for payment.lab.test and HTTP 200
for inventory.lab.test. Keep explicit temporary-CA verification enabled.
Stop the listener and remove the two private keys in the lab directory.

## Recorded investigation

From the extracted Chapter 17 folder, verify
`sha256sum -c incident-017.sha256`, then run
`python3 analyze_network_flows.py incident-017/network-flow.jsonl`.
The incident policies are recorded evidence. Inspect them offline.
