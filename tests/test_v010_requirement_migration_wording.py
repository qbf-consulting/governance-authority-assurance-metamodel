"""Retained identifiers must disclose source wording changes before migration."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("migration", ROOT / "scripts/generate_v010_requirement_migration.py")
migration = importlib.util.module_from_spec(spec)
spec.loader.exec_module(migration)


def test_crosswalk_surfaces_every_retained_wording_change():
    data = migration.build()
    assert json.loads(migration.OUT.read_text()) == data
    changed = {row["id"] for row in data["requirements"] if row.get("wordingChanged")}
    assert changed == {
        "GAAM-AGT-006", "GAAM-AGT-007", "GAAM-APR-001", "GAAM-ART-002",
        "GAAM-AUTH-008", "GAAM-DEL-001", "GAAM-GF-004", "GAAM-MAG-002",
        "GAAM-OUT-003", "GAAM-PROF-001", "GAAM-RED-002", "GAAM-RUN-005",
        "GAAM-SAFE-003",
    }
    assert data["counts"]["retainedWordingChanged"] == len(changed)
    assert all(row.get("wordingChanged") is True or "sourceWording" not in row
               for row in data["requirements"])
    assert all(row["sourceWording"] for row in data["requirements"] if row.get("wordingChanged"))
    assert "BCP 47" in next(row["sourceWording"] for row in data["requirements"]
                            if row["id"] == "GAAM-GF-004")
