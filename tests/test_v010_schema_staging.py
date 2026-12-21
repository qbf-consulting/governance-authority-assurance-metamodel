"""Final-ID schema staging is reproducible but is not remote publication."""
import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "candidate/v0.10.0"
spec = importlib.util.spec_from_file_location("stage", ROOT / "scripts/stage_v010_schemas.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_all_final_id_bytes_and_relative_refs_resolve_without_changing_history(tmp_path):
    historical = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in (ROOT / "schemas").glob("*.schema.json")}
    out = tmp_path / "v0.10.0/schemas"
    digests = module.stage(out)
    plan = json.loads((BASE / "identifier-plan.json").read_text())
    assert len(digests) == len(list(out.glob("*.schema.json"))) == 16
    resources = {}
    for item in plan["schemaMappings"]:
        name = item["family"] + ".schema.json"
        original = (BASE / "schemas" / name).read_bytes()
        expected = original.replace(item["candidateId"].encode(), item["releaseId"].encode())
        assert (out / name).read_bytes() == expected
        assert hashlib.sha256(expected).hexdigest() == digests[name]
        schema = json.loads(expected)
        assert schema["$id"] == item["releaseId"]
        resources[item["releaseId"]] = Resource.from_contents(schema)
    registry = Registry().with_resources(resources.items())
    package = json.loads((BASE / "examples/gaam-package.json").read_text())
    validator = Draft202012Validator(json.loads((out / "gaam-package.schema.json").read_text()),
                                     registry=registry)
    assert validator.is_valid(package)  # Relative declaration $ref resolves at final ID.
    assert {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (ROOT / "schemas").glob("*.schema.json")} == historical
    with pytest.raises(ValueError, match="already exists"):
        module.stage(out)


def test_staging_rejects_redirected_ids_and_candidate_refs(tmp_path):
    source = tmp_path / "source"
    shutil.copytree(BASE, source)
    plan_path = source / "identifier-plan.json"
    plan = json.loads(plan_path.read_text())
    plan["releaseSchemaBase"] = "https://other.example/v0.10.0/schemas/"
    plan_path.write_text(json.dumps(plan))
    with pytest.raises(ValueError, match="inventory differs"):
        module.stage(tmp_path / "rejected", source)
    assert not (tmp_path / "rejected").exists()

    plan_path.write_bytes((BASE / "identifier-plan.json").read_bytes())
    schema_path = source / "schemas/gaam-package.schema.json"
    schema = json.loads(schema_path.read_text())
    schema["properties"]["parameterDeclarations"]["$ref"] = plan["schemaMappings"][0]["candidateId"]
    schema_path.write_text(json.dumps(schema))
    with pytest.raises(ValueError, match="candidate schema reference"):
        module.stage(tmp_path / "rejected", source)
    assert not (tmp_path / "rejected").exists()


def test_cli_produces_local_preflight_not_a_published_identity(tmp_path):
    out = tmp_path / "release-schemas"
    command = [sys.executable, str(ROOT / "scripts/stage_v010_schemas.py"),
               "--output", str(out)]
    first = subprocess.run(command, text=True, capture_output=True, check=True)
    result = json.loads(first.stdout)
    assert result["edition"] == "0.10.0"
    assert result["status"] == "local-preflight-only"
    assert len(result["sha256"]) == 16
    second = subprocess.run(command, text=True, capture_output=True)
    assert second.returncode != 0 and "already exists" in second.stderr
