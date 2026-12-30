"""The prepared edition must be consumable without an old or draft contract leak."""
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from materialize_v010_release import outputs
from generate_plaintext_spec import render


def test_versioned_sources_preserve_candidate_contract_and_final_schema_ids(tmp_path):
    generated = outputs()
    assert len(generated) == 40
    assert all((ROOT / path).read_bytes() == data for path, data in generated.items())
    source = (ROOT / "v0.10.0/specification.md").read_text()
    assert "**Version:** 0.10.0" in source
    assert "Incomplete normative draft" not in source
    assert "/candidate/v0.10.0/schemas/" not in source
    for path in (ROOT / "v0.10.0/schemas").glob("*.schema.json"):
        schema = json.loads(path.read_text())
        assert schema["$id"].endswith("/v0.10.0/schemas/" + path.name)
        assert "/candidate/" not in schema["$id"]
    assert len(list((ROOT / "v0.10.0/schemas").glob("*.schema.json"))) == 16

    release = tmp_path / "release.json"
    release.write_text(json.dumps({"normativeSpecification": "v0.10.0/specification.md"}))
    printed = render(ROOT, release)
    assert "Version: 0.10.0" in printed
    assert "GAAM-AGT-027" in printed
    assert "Incomplete normative draft" not in printed


def test_versioned_authority_schema_rejects_missing_source_field():
    schema = json.loads((ROOT / "v0.10.0/schemas/authority.schema.json").read_text())
    authority = json.loads((ROOT / "candidate/v0.10.0/examples/authority-path.json").read_text())["authority"]
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    assert validator.is_valid(authority)
    authority.pop("authoritySource")
    assert not validator.is_valid(authority)
