"""
Test suite for orchestrator/scanner_driver.py's cap_findings().

Covers the severity-vocabulary boundary this ticket exists to fix:
the scanner aggregate (aggregate_json.py) emits lowercase severity
strings; forensify's domain-agent prompts and synthesis_presenter.py
emit UPPERCASE. cap_findings() is the seam between the two — it must
match either case for its own grouping/sort, while returning each
finding's severity string untouched.
"""
from __future__ import annotations

import sys
from pathlib import Path

ORCH_DIR = Path(__file__).resolve().parent.parent / "orchestrator"
sys.path.insert(0, str(ORCH_DIR.parent))

from orchestrator.scanner_driver import cap_findings  # noqa: E402


class TestCapFindingsSeverityCase:
    def test_lowercase_severity_is_not_dropped(self):
        findings = [
            {"finding_id": "a", "severity": "critical"},
            {"finding_id": "b", "severity": "high"},
        ]
        assert cap_findings(findings) == findings

    def test_uppercase_severity_still_works(self):
        findings = [
            {"finding_id": "a", "severity": "CRITICAL"},
            {"finding_id": "b", "severity": "HIGH"},
        ]
        assert cap_findings(findings) == findings

    def test_findings_keep_their_own_severity_string_untouched(self):
        findings = [{"finding_id": "a", "severity": "critical"}]
        result = cap_findings(findings)
        assert result[0]["severity"] == "critical"

    def test_lowercase_severity_sorted_correctly(self):
        findings = [
            {"finding_id": "info", "severity": "info"},
            {"finding_id": "crit", "severity": "critical"},
            {"finding_id": "med", "severity": "medium"},
        ]
        result = cap_findings(findings)
        assert [f["finding_id"] for f in result] == ["crit", "med", "info"]

    def test_mixed_case_across_findings_all_grouped_together(self):
        findings = [
            {"finding_id": "a", "severity": "HIGH"},
            {"finding_id": "b", "severity": "high"},
            {"finding_id": "c", "severity": "High"},
        ]
        result = cap_findings(findings, max_per_severity=2)
        # all three are the same severity bucket regardless of case; cap applies across it
        assert len(result) == 2
