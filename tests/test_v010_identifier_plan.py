"""Identifier planning rejects drift without claiming remote publication."""
import importlib.util
import json
import shutil
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("ids", ROOT / "scripts/generate_v010_identifier_plan.py")
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def test_candidate_identifiers_and_historical_boundary(tmp_path, monkeypatch):
    plan = module.build()
    assert len(plan["schemaMappings"]) == 16
    assert all(item["releaseId"] == plan["releaseSchemaBase"] + item["family"] + ".schema.json"
               for item in plan["schemaMappings"])
    assert all("/candidate/" in item["candidateId"] and "/candidate/" not in item["releaseId"]
               for item in plan["schemaMappings"])
    assert all(token.startswith("gaam:") for token in plan["localProfileTokens"] + plan["localVocabularyTokens"])
    historic = json.loads((ROOT / plan["historicalResolverMap"]).read_text())
    assert historic["semanticBaseline"] == "0.9.0"
    assert historic["canonicalIdPrefix"] != plan["releaseSchemaBase"]

    candidate = tmp_path / "v0.10.0"
    shutil.copytree(module.BASE, candidate)
    authority = candidate / "schemas/authority.schema.json"
    changed = json.loads(authority.read_text())
    changed["$id"] = plan["releaseSchemaBase"] + authority.name
    authority.write_text(json.dumps(changed))
    monkeypatch.setattr(module, "BASE", candidate)
    with pytest.raises(ValueError, match="candidate identifier mismatch"):
        module.build()
