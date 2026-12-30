"""Mirror map cannot turn unknown identifiers into trusted publications."""
import json
import hashlib
import subprocess
import sys
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from scripts.resolve_historical_schema import resolve

ROOT = Path(__file__).resolve().parents[1]


def test_map_is_informative_and_prefix_is_exact():
    m = json.loads((ROOT / "docs/schema-resolver-map.json").read_text())
    catalog = json.loads((ROOT / "schemas/catalog.json").read_text())
    assert m["status"] == "informative-derived"
    assert m["canonicalIdPrefix"] == catalog["base"]
    assert all(x["id"].startswith(m["canonicalIdPrefix"]) for x in catalog["schemas"])
    assert "not established" in m["liveness"]


def test_all_historical_ids_resolve_to_pinned_local_bytes():
    catalog = json.loads((ROOT / "schemas/catalog.json").read_text())
    pins = json.loads((ROOT / "docs/historical-schema-pins-v0.9.0.json").read_text())
    expected = {row["path"]: row["sha256"] for row in pins["files"]}
    assert len(catalog["schemas"]) == 13
    for entry in catalog["schemas"]:
        data = resolve(entry["id"])
        assert data == (ROOT / "schemas" / entry["name"]).read_bytes()
        assert hashlib.sha256(data).hexdigest() == expected["schemas/" + entry["name"]]
        assert json.loads(data)["$id"] == entry["id"]


@pytest.mark.parametrize("suffix", ["", "../authority.schema.json", "authority.schema.json?latest", "unknown.schema.json"])
def test_historical_cli_rejects_non_catalogue_ids_without_output(suffix):
    base = json.loads((ROOT / "schemas/catalog.json").read_text())["base"]
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/resolve_historical_schema.py"), base + suffix],
        cwd=ROOT, capture_output=True, check=False,
    )
    assert result.returncode == 1
    assert result.stdout == b""
    assert b"UNKNOWN_HISTORICAL_SCHEMA_ID" in result.stderr


def test_historical_cli_emits_exact_frozen_bytes():
    entry = json.loads((ROOT / "schemas/catalog.json").read_text())["schemas"][3]
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts/resolve_historical_schema.py"), entry["id"]],
        cwd=ROOT, capture_output=True, check=False,
    )
    assert result.returncode == 0
    assert result.stderr == b""
    assert result.stdout == (ROOT / "schemas" / entry["name"]).read_bytes()
    historical = json.loads((ROOT / "examples/governed-ecosystem-operations/authority.valid.json").read_text())
    Draft202012Validator(json.loads(result.stdout)).validate(historical)
    historical.pop("authoritySource")
    assert not Draft202012Validator(json.loads(result.stdout)).is_valid(historical)


def test_historical_resolver_rejects_changed_bytes_even_with_same_id(tmp_path):
    entry = json.loads((ROOT / "schemas/catalog.json").read_text())["schemas"][3]
    for relative in ("schemas/catalog.json", "docs/schema-resolver-map.json", "docs/historical-schema-pins-v0.9.0.json"):
        target = tmp_path / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / relative).read_bytes())
    schema = json.loads((ROOT / "schemas" / entry["name"]).read_text())
    schema["description"] = "tampered but still schema-valid"
    (tmp_path / "schemas" / entry["name"]).write_text(json.dumps(schema))
    with pytest.raises(ValueError, match="HISTORICAL_SCHEMA_BYTES_CHANGED"):
        resolve(entry["id"], tmp_path)


def test_candidate_id_cannot_fall_back_to_historical_schema():
    candidate = json.loads((ROOT / "candidate/v0.10.0/schemas/authority.schema.json").read_text())["$id"]
    with pytest.raises(ValueError, match="UNKNOWN_HISTORICAL_SCHEMA_ID"):
        resolve(candidate)
