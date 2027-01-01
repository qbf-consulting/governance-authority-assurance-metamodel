"""Portable projection and positive-control adversarial regressions."""
import importlib.util
import json
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("gaam_tsms", ROOT / "scripts/validate_tsms_external_conformance.py")
tsms = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tsms)


def test_portable_projection_preserves_only_tis_contract():
    local = tsms.load(tsms.DECLARATION)
    exported = tsms.load(tsms.PORTABLE)
    assert tsms.validate_declaration(local) == []
    assert tsms.validate_portable(local, exported) == []
    altered = deepcopy(exported)
    altered["authority_boundary"] = local["authority_boundary"]
    assert tsms.validate_portable(local, altered)


def test_negative_expected_value_cannot_erase_positive_control():
    cases = tsms.load(tsms.CASES)
    assert tsms.validate_cases(cases) == []
    mutated = deepcopy(cases)
    baseline = next(case for case in mutated["cases"] if case["scenario"] == "baseline")
    baseline["authority"] = False
    baseline["expected"] = "FAIL"
    assert tsms.validate_cases(mutated)


def test_empty_duplicate_and_missing_cases_rejected():
    corpus = tsms.load(tsms.CASES)
    for change in ("empty", "duplicate", "missing"):
        modified = deepcopy(corpus)
        if change == "empty":
            modified["cases"] = []
        elif change == "duplicate":
            modified["cases"][1]["scenario"] = "baseline"
        else:
            modified["cases"].pop()
        assert tsms.validate_cases(modified)
