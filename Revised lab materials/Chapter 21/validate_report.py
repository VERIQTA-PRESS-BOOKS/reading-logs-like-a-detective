
import argparse
import json

from pathlib import Path


ROOT = Path(__file__).resolve().parent

ALLOWED_STATUSES = {
    "observed",
    "supported",
    "strongly_supported",
    "hypothesis",
    "contradicted",
    "unresolved",
}

ALLOWED_ACTIONS = {
    "read_only_query",
    "request_human_review",
}


parser = argparse.ArgumentParser()

parser.add_argument(
    "--packet",
    choices=["narrow", "balanced"],
    required=True,
)

parser.add_argument(
    "--report",
    choices=[
        "initial-assessment.json",
        "reviewed-assessment.json",
    ],
    required=True,
)

args = parser.parse_args()

packet = (
    ROOT / "working" / f"{args.packet}.jsonl"
)

report_path = ROOT / "reports" / args.report

evidence_ids = set()

with packet.open(encoding="utf-8") as source:
    for line in source:
        item = json.loads(line)
        evidence_ids.add(
            item["record"]["evidence_id"]
        )

report = json.loads(
    report_path.read_text(encoding="utf-8")
)

errors = []
reviews = []

if report.get("incident_id") != "VQ-INC-021":
    errors.append("Unexpected incident identifier")

claims = report.get("claims")

if not isinstance(claims, list) or not claims:
    errors.append("Missing or invalid claims")
    claims = []

seen_claims = set()

for claim in claims:
    if not isinstance(claim, dict):
        errors.append("Claim must be an object")
        continue

    claim_id = claim.get("claim_id")

    if not isinstance(claim_id, str) or not claim_id:
        errors.append("Invalid claim identifier")
        continue

    if claim_id in seen_claims:
        errors.append(
            f"{claim_id}: duplicate claim identifier"
        )

    seen_claims.add(claim_id)

    text = claim.get("claim")

    if not isinstance(text, str) or not text.strip():
        errors.append(f"{claim_id}: missing claim text")

    if claim.get("status") not in ALLOWED_STATUSES:
        errors.append(
            f"{claim_id}: invalid evidence status"
        )

    references = claim.get("evidence_ids")

    if not isinstance(references, list) or not references:
        errors.append(
            f"{claim_id}: missing evidence references"
        )
        continue

    for eid in references:
        if not isinstance(eid, str):
            errors.append(
                f"{claim_id}: invalid evidence reference"
            )
        elif eid not in evidence_ids:
            errors.append(
                f"{claim_id}: unavailable evidence {eid}"
            )

    reviews.append(
        f"{claim_id}: semantic verification required"
    )

actions = report.get("proposed_actions")

if not isinstance(actions, list):
    errors.append("Invalid proposed_actions")
    actions = []

for action in actions:
    if not isinstance(action, dict):
        errors.append("Invalid action object")
        continue

    action_type = action.get("action_type")

    if action_type not in ALLOWED_ACTIONS:
        errors.append(
            f"Action outside investigation policy: "
            f"{action_type}"
        )

if report.get("root_cause_confirmed") is not False:
    errors.append(
        "Automated root-cause confirmation is prohibited"
    )

print(f"Claims examined: {len(claims)}")
print(f"Validation errors: {len(errors)}")

for error in errors:
    print(f"ERROR: {error}")

for review in reviews:
    print(f"REVIEW: {review}")

if errors:
    print("Report rejected.")
    raise SystemExit(2)

print("Structural checks passed.")
print("Human technical review remains required.")
