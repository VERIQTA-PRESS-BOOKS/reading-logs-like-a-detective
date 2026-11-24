# VQ-RLD-LAB-014: Independent evidence worksheet

1. Inventory each source with origin, boot, and timestamp semantics.
2. Match kernel OOM to process termination using boot, instance, cgroup and lifecycle, not PID alone.
3. Identify the gateway event that occurred after termination; explain why it is not an application log.
4. Calculate `memory.events.local` counter deltas and state what `memory.max` does not measure.
5. Separate kernel OOM from systemd-oomd monitoring and unrelated previous-boot events.
6. State what is established and what evidence would distinguish a leak, workload change, or limit mismatch.
7. Complete the separate independent storage case: map export path to mount namespace and block device.
