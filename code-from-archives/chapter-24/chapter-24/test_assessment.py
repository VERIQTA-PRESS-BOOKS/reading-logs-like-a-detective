
import unittest

from assess_incident import (
    assess_recovery,
    connection_ownership,
    reconciliation_candidates,
    review_actions
)


class IncidentAssessmentTests(unittest.TestCase):

    def test_connection_ownership(self):
        records = [
            {
                "request_id": "req-test",
                "event": "connection_acquired",
                "connection_id": "conn-01",
                "timestamp": "2025-11-30T02:15:10.110Z"
            },
            {
                "request_id": "req-test",
                "event": "connection_released",
                "connection_id": "conn-01",
                "timestamp": "2025-11-30T02:15:25.170Z"
            }
        ]

        self.assertAlmostEqual(
            connection_ownership(records, "req-test"),
            15.060
        )

    def test_missing_release_is_rejected(self):
        records = [
            {
                "request_id": "req-test",
                "event": "connection_acquired",
                "connection_id": "conn-01",
                "timestamp": "2025-11-30T02:15:10.110Z"
            }
        ]

        with self.assertRaises(ValueError):
            connection_ownership(records, "req-test")

    def test_checkout_recovered_queue_not_recovered(self):
        rows = [
            {
                "window_end": "02:50:00",
                "eligible_requests": "10000",
                "bad_requests": "7",
                "p95_ms": "190",
                "ready_replicas": "8",
                "expected_replicas": "8",
                "notification_backlog": "420"
            }
        ]

        result = assess_recovery(rows)[0]

        self.assertAlmostEqual(
            result["good_rate"], 99.93
        )

        self.assertTrue(
            result["checkout_targets_met"]
        )

        self.assertFalse(
            result["queue_target_met"]
        )

    def test_invalid_request_counts(self):
        rows = [
            {
                "window_end": "02:50:00",
                "eligible_requests": "0",
                "bad_requests": "0",
                "p95_ms": "190",
                "ready_replicas": "8",
                "expected_replicas": "8",
                "notification_backlog": "420"
            }
        ]

        with self.assertRaises(ValueError):
            assess_recovery(rows)

    def test_captured_payment_with_http_failure(self):
        rows = [
            {
                "operation_id": "OP-TEST",
                "order_id": "ORD-TEST",
                "http_status": "504",
                "payment_status": "captured",
                "notification_status": "unknown"
            }
        ]

        result = reconciliation_candidates(rows)

        self.assertEqual(len(result), 1)

        self.assertIn(
            "captured_payment_with_http_failure",
            result[0]["reasons"]
        )

    def test_recorded_approval_does_not_grant_authority(self):
        actions = [
            {
                "action_id": "ACT-TEST",
                "approval_status": "approved",
                "approval_ref": "TEST-APPROVAL",
                "verification_defined": True
            }
        ]

        result = review_actions(actions)[0]

        self.assertTrue(result["recorded_approval"])

        self.assertFalse(
            result["execution_authorized_by_tool"]
        )


if __name__ == "__main__":
    unittest.main()
