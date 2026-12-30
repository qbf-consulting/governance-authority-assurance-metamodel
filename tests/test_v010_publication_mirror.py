"""The Pages publishing path must not substitute frozen schemas for the new edition."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_two_editions_and_cross_edition_substitution(tmp_path):
    module_path = ROOT / "scripts/publish_versioned_schemas.py"
    spec = importlib.util.spec_from_file_location("publish_versioned_schemas", module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.SITE = tmp_path
    assert module.main() == 0
    old = tmp_path / "v0.9.0/schemas/authority.schema.json"
    new = tmp_path / "v0.10.0/schemas/authority.schema.json"
    assert old.read_bytes() == (ROOT / "schemas/authority.schema.json").read_bytes()
    assert new.read_bytes() == (ROOT / "v0.10.0/schemas/authority.schema.json").read_bytes()
    assert new.read_bytes() != old.read_bytes()

    verifier = ROOT / "scripts/verify_canonical_publication.py"
    def verify(edition):
        p = subprocess.run([sys.executable, str(verifier), "--site-root", str(tmp_path), "--edition", edition], capture_output=True, text=True)
        return p.returncode, json.loads(p.stdout)
    assert verify("0.9.0")[1]["status"] == "pass"
    code, report = verify("0.10.0")
    assert code == 0 and report["status"] == "pass" and len(report["checks"]) == 16

    new.write_bytes(old.read_bytes())
    code, report = verify("0.10.0")
    assert code != 0 and report["status"] == "fail"
    assert next(x for x in report["checks"] if x["schema"] == new.name)["status"] == "fail"
    assert verify("0.9.0")[1]["status"] == "pass"
