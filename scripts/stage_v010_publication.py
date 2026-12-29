#!/usr/bin/env python3
"""Stage immutable v0.10 source inputs without changing the active release."""
import argparse
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

from stage_v010_schemas import ROOT, stage

SOURCE = ROOT / "candidate/v0.10.0"


def prepare(output):
    output = Path(output).resolve()
    if output.exists():
        raise ValueError("output already exists")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="gaam-v010-publication-", dir=output.parent) as temp:
        staged = Path(temp) / "v0.10.0"
        staged.mkdir()
        stage(staged / "schemas")
        shutil.copy2(SOURCE / "specification.md", staged / "specification.md")
        for name in ("profiles", "vocabularies"):
            shutil.copytree(SOURCE / name, staged / name)
        files = sorted(p for p in staged.rglob("*") if p.is_file())
        manifest = {str(p.relative_to(staged)): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
        (staged / "staging-manifest.json").write_text(json.dumps({
            "edition": "0.10.0", "status": "preflight-not-published", "sha256": manifest
        }, indent=2) + "\n")
        staged.rename(output)
    return len(manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        count = prepare(args.output)
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    print(json.dumps({"status": "preflight-not-published", "files": count}))
