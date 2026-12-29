"""Promotion staging never rewrites the published 0.9 contract."""
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from stage_v010_publication import prepare


def test_staged_inputs_are_pinned_and_do_not_replace_historical_sources(tmp_path):
    historical = (ROOT / "schemas/authority.schema.json").read_bytes()
    output = tmp_path / "v0.10.0"
    assert prepare(output) >= 40
    manifest = json.loads((output / "staging-manifest.json").read_text())
    assert manifest["status"] == "preflight-not-published"
    assert len(list((output / "schemas").glob("*.schema.json"))) == 16
    assert all(hashlib.sha256((output / name).read_bytes()).hexdigest() == digest
               for name, digest in manifest["sha256"].items())
    assert (ROOT / "schemas/authority.schema.json").read_bytes() == historical
    with pytest.raises(ValueError, match="already exists"):
        prepare(output)
