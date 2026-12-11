"""Normative obligations must remain before the informative annexes."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("profiles", ROOT / "scripts" / "validate_v010_profiles.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_candidate_sections_and_obligations_have_one_order():
    text = module.SOURCE.read_text()
    assert module.check_structure(text) == []
    assert "## 17. Canonical governance artifacts" in text
    assert "## Annex E. Illustrative examples (informative)" in text


def test_duplicate_section_and_late_normative_obligation_fail():
    text = module.SOURCE.read_text()
    duplicate = text.replace("## 18. Artifact precedence", "## 17. Artifact precedence")
    assert any("out of order" in e for e in module.check_structure(duplicate))
    late = text + "\n**GAAM-TEST-999:** A late obligation **MUST** fail.\n"
    assert any("after informative annexes" in e for e in module.check_structure(late))
