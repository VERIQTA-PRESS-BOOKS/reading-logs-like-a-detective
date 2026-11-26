# Separate worked solution — VQ-RLD-CASE-022

The synthetic EC2 control-plane event reports authorization of TCP/22 ingress from 0.0.0.0/0 in a specified security group. The rule-state snapshot later reports the rule present. This is a serious configuration observation, but it neither proves SSH reachability nor a successful login.

CloudTrail reports use of an assumed role, with a distinct session identifier. The pipeline's role-name match and overlapping time are not enough to tie the event to deployment run `run-42`. Establish the originating STS session, credentials or source identity, and pipeline run execution before attribution. The approved change describes HTTPS on port 443; the observed SSH rule is out of that documented scope. The record cannot distinguish an erroneous deployment, another authorized operation, an exception, or unauthorized role use.

Partial flow data cannot exclude network access. Check attachments, routes, ACLs, interface addressing, listening service, host firewall, host-authentication logs, flow telemetry configuration and affected intervals. Preserve conclusions about configuration, effective exposure and actual access as separate claims.
