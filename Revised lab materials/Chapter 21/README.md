# Chapter 21

Verify SHA256SUMS from the extracted companion root. Open this folder from
that root and run the following:

    RUN=$(bash prepare-run.sh) || exit 1
    cd "$RUN"

Use Bash, Python 3.10+, jq and GNU coreutils on Linux or WSL2. Each
execution creates a fresh run. Work through the scripts in the lab order.
The supplied reports are examples to evaluate, and the evidence is synthetic.
The core lab requires no external model. Keep optional model work separate.
