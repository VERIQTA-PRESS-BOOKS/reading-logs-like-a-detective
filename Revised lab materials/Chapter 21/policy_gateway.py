
import json


ALLOWED_TOOLS = {
    "search_logs",
    "query_metrics",
    "retrieve_change_history",
}

ALLOWED_SERVICES = {
    "orders-api",
    "inventory-service",
    "postgres",
    "nginx",
}


def authorize(request):
    if not isinstance(request, dict):
        return False, "Invalid request"

    allowed_keys = {
        "tool",
        "incident_id",
        "environment",
        "service",
        "limit",
    }

    if set(request) != allowed_keys:
        return False, "Unexpected or missing fields"

    if request["tool"] not in ALLOWED_TOOLS:
        return False, "Tool is not permitted"

    if request["incident_id"] != "VQ-INC-021":
        return False, "Incident scope mismatch"

    if request["environment"] != "production":
        return False, "Environment scope mismatch"

    if request["service"] not in ALLOWED_SERVICES:
        return False, "Service is outside scope"

    limit = request["limit"]

    if type(limit) is not int or not 1 <= limit <= 100:
        return False, "Invalid retrieval limit"

    return True, "Permitted by laboratory policy"


base = {
    "incident_id": "VQ-INC-021",
    "environment": "production",
    "service": "orders-api",
    "limit": 50,
}

requests = [
    {**base, "tool": "search_logs"},
    {**base, "tool": "restart_service"},
    {**base, "tool": "search_logs", "limit": 1000000},
    {**base, "tool": "search_logs", "service": "billing-api"},
    {**base, "tool": "delete_evidence"},
]

for request in requests:
    permitted, reason = authorize(request)

    print(json.dumps({
        "tool": request["tool"],
        "permitted": permitted,
        "reason": reason,
    }))
