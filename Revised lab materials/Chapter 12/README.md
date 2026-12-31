# Chapter 12: What the Operating System Was Trying to Tell You

From the extracted companion root, run `sha256sum -c SHA256SUMS`.
Open `Revised lab materials/Chapter 12`. Run the supplied files directly.

Use a disposable Linux VM with at least 2 GiB of RAM, systemd as PID 1,
cgroup v2 with the memory controller, and Python 3.10 or newer at
/usr/bin/python3. Install Bash, sudo, jq, GNU coreutils and findutils,
procps, util-linux, and e2fsprogs. The storage lab requires loop-device
support. Keep the original memory, swap and runtime limits in place.

## 012-A: Memory boundary

Run `bash run-memory-lab.sh --local-lab-only bounded` first. Then run
`bash run-memory-lab.sh --local-lab-only retain`. Type LAB12 when
prompted. Open the exact evidence directory printed after each invocation
and verify its SHA256SUMS. Read outcome.txt, runner-status.txt and
collection-status.tsv separately. The wrapper returns zero for
bounded_completed or retained_oom_verified. Exit 1 indicates a different
or unverified outcome. Exit 2 indicates incomplete collection or a
missing prerequisite. Preserve the capture before retrying.

Run collect-os-evidence.sh with the actual unit and start time from a
capture's unit.txt and start-time.txt. A transient unit's cgroup can be
gone by collection time. The collector reports that fact and preserves
the journals it can retrieve. Post-exit MemoryPeak does not establish
the workload's peak. Use the matching journal records to classify the
result, and record any unavailable evidence.

## 012-B: Descriptor limit

Run `python3 fd_workload.py`. Record the reported limit, number opened,
errno and whether a fresh open succeeded after releasing the descriptors.

## 012-C: Storage boundaries

Run `bash storage-lab.sh --local-lab-only` and type STORAGE12. The script
mounts a dedicated 32 MiB image, unmounts it and removes its temporary
workspace. It retains the capture. Verify SHA256SUMS in the printed
capture directory. Compare errno and byte counts with df output. A short
write is recorded as a short write. An actual kernel ENOSPC exception is
recorded with its errno.

## 012-D: Container observations

From the companion root, open Revised lab materials/Chapter 04 and follow
its README to start the five services on your disposable Docker Engine.
Verify the project and the running containers before collecting stats.
Follow Chapter 12 for the resource and process-limit checks. Use Chapter
4's ordinary shutdown instructions when finished.

## Export examples

The stream_export function expects a cursor that has already executed
the query, with a positive batch size. Measure buffering in the database
driver and HTTP path before drawing conclusions about end-to-end memory.
