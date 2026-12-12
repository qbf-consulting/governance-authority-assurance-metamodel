"""Candidate threat lists must be indexed without invented control evidence."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("threats", ROOT / "scripts/generate_v010_threat_inventory.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_inventory_covers_each_named_class_and_discloses_gaps():
    data = module.build(module.SOURCE.read_text())
    assert len(data["threats"]) == 36
    assert json.loads(module.OUTPUT.read_text()) == data
    assert len({(t["sourceSection"], t["sourceLabel"]) for t in data["threats"]}) == 36
    assert all(not t["tests"] and t["unresolvedGap"]["trackingIssue"] == 135 for t in data["threats"])
    old = json.loads((ROOT / "threat-model/threat-register.json").read_text())
    assert old["version"] == "0.9.0" and len(old["threats"]) == 7


def test_added_or_removed_spec_threat_invalidates_generated_inventory():
    text = module.SOURCE.read_text()
    added = text.replace("- sybil attacks;", "- sybil attacks;\n- invented vector;")
    assert module.build(added) != json.loads(module.OUTPUT.read_text())
    removed = text.replace("- sybil attacks;\n", "")
    assert module.build(removed) != json.loads(module.OUTPUT.read_text())
