"""The published 0.9 readiness builder cannot count a candidate report."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_readiness_builder_rejects_cross_edition_and_mixed_profile_reports(tmp_path):
    checkout = tmp_path / "checkout"
    shutil.copytree(ROOT, checkout, ignore=shutil.ignore_patterns(".git", ".venv", "__pycache__", ".pytest_cache"))
    reports = checkout / "implementation-reports/reports"
    reports.mkdir(exist_ok=True)
    historical = json.loads((checkout / "implementation-reports/fixtures/valid-independent-report.json").read_text())
    historical.update(reportId="GAAM-IR-HISTORICAL-TEST", reportStatus="accepted", synthetic=False)
    historical["review"] = {
        "acceptedBy": "urn:example:test-reviewer",
        "acceptedAt": "2026-12-28T00:00:00Z",
        "decisionEvidence": "implementation-reports/examples/illustrative-report.md",
    }
    (reports / "historical.json").write_text(json.dumps(historical))
    candidate = dict(historical, reportId="GAAM-IR-CANDIDATE-TEST", gaamVersion="0.10.0")
    (reports / "candidate.json").write_text(json.dumps(candidate))
    mixed = dict(historical, reportId="GAAM-IR-MIXED-TEST",
                 profiles=["gaam:profile:foundation:0.9.0", "gaam:profile:agentic-systems:0.10.0"])
    (reports / "mixed.json").write_text(json.dumps(mixed))
    no_decision = dict(historical, reportId="GAAM-IR-NO-DECISION", review={
        "acceptedBy": None, "acceptedAt": None, "decisionEvidence": None})
    (reports / "no-decision.json").write_text(json.dumps(no_decision))
    missing = dict(historical, reportId="GAAM-IR-MISSING-DECISION", review={
        **historical["review"], "decisionEvidence": "implementation-reports/reports/nonexistent.md"})
    (reports / "missing-decision.json").write_text(json.dumps(missing))
    escaped = dict(historical, reportId="GAAM-IR-ESCAPED-DECISION", review={
        **historical["review"], "decisionEvidence": "../outside.md"})
    (reports / "escaped-decision.json").write_text(json.dumps(escaped))

    result = subprocess.run([sys.executable, str(checkout / "scripts/build_candidate_readiness.py")],
                            cwd=checkout, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    evidence = json.loads((checkout / "governance/candidate-readiness.json").read_text())["evidence"]
    # The active v0.10 dashboard cannot promote historical 0.9 evidence.
    assert evidence["acceptedImplementationReports"] == []
    assert evidence["independentImplementationEvidenceSatisfied"] is False
