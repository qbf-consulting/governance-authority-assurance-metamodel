"""Negative evidence for release-versus-specification-edition publication identity."""
import json
import sys
from pathlib import Path
import yaml
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from version_identity import check_repository,check_identity

def fixture():
    release=json.loads((ROOT/"release.json").read_text())
    source=(ROOT/release["normativeSpecification"]).read_text()
    index=(ROOT/"docs/current-specification.md").read_text()
    status=yaml.safe_load((ROOT/"PROJECT-STATUS.yaml").read_text())
    return release,source,index,status,(ROOT/"VERSION").read_text().strip()

def test_current_consumer_identity():
    assert check_repository(ROOT)==[]
    a,b,c,d,e=fixture()
    assert a["version"]=="0.9.5" and a["specificationEdition"]=="0.9.0"
    assert a["semanticBaseline"]==a["canonicalArtifactVersion"]=="0.9.0"
    assert check_identity(a,b,c,d,e)==[]

def test_fake_edition_without_new_normative_source_fails():
    a,b,c,d,e=fixture()
    a["specificationEdition"]="0.9.5"
    issues=check_identity(a,b,c,d,e)
    assert any("document title" in x for x in issues)
    assert any("semantic baseline" in x for x in issues)

def test_legacy_release_identity_drift_fails():
    a,b,c,d,e=fixture()
    a["normativeVersion"]="0.9.0"
    assert any("legacy Candidate" in x for x in check_identity(a,b,c,d,e))

def test_stale_current_edition_page_fails():
    a,b,c,d,e=fixture()
    c=c.replace("**Current specification edition:** v0.9.0","**Current specification edition:** v0.9.5")
    assert any("index edition" in x for x in check_identity(a,b,c,d,e))

def test_historical_permalink_drift_fails():
    a,b,c,d,e=fixture()
    b=b.replace("permalink: /specification/gaam-v0.9.0/","permalink: /specification/gaam-v0.9.5/")
    assert any("historical permalink" in x for x in check_identity(a,b,c,d,e))

def test_status_and_schema_namespace_drift_fail():
    a,b,c,d,e=fixture()
    d["project"]["specification_edition"]="0.9.5"
    a["schemaBase"]=a["schemaBase"].replace("v0.9.0","v0.9.5")
    issues=check_identity(a,b,c,d,e)
    assert any("PROJECT-STATUS specification" in x for x in issues)
    assert any("schemaBase canonical" in x for x in issues)

def test_missing_specification_edition_fails_closed():
    a,b,c,d,e=fixture()
    a.pop("specificationEdition")
    assert check_identity(a,b,c,d,e)==["missing or invalid specificationEdition"]


def proposed_new_edition():
    release, source, index, status, _ = fixture()
    release.update({"version":"0.10.0", "normativeVersion":"0.10.0",
                    "candidateBaseline":"0.10.0", "specificationEdition":"0.10.0",
                    "semanticBaseline":"0.10.0", "canonicalArtifactVersion":"0.10.0",
                    "normativeChange":True})
    release["schemaBase"] = release["schemaBase"].replace("v0.9.0", "v0.10.0")
    source = source.replace("**Version:** 0.9.0", "**Version:** 0.10.0")
    source = source.replace("permalink: /specification/gaam-v0.9.0/", "permalink: /specification/gaam-v0.10.0/")
    index = index.replace("**Current specification edition:** v0.9.0", "**Current specification edition:** v0.10.0")
    index = index.replace("**Current Candidate distribution and implementation kit:** v0.9.5",
                          "**Current Candidate distribution and implementation kit:** v0.10.0")
    status["project"].update({"specification_edition":"0.10.0", "normative_baseline":"0.10.0",
                              "semantic_baseline":"0.10.0", "canonical_artifact_version":"0.10.0"})
    return release,source,index,status,"0.10.0"


def test_new_normative_edition_aligns_with_initial_release():
    assert check_identity(*proposed_new_edition()) == []


def test_normative_promotion_with_release_skew_fails():
    release,source,index,status,_ = proposed_new_edition()
    release.update({"version":"0.10.1", "normativeVersion":"0.10.1", "candidateBaseline":"0.10.1"})
    status["project"]["normative_baseline"] = "0.10.1"
    index = index.replace("**Current Candidate distribution and implementation kit:** v0.10.0",
                          "**Current Candidate distribution and implementation kit:** v0.10.1")
    assert any("new normative edition must align" in x for x in check_identity(release,source,index,status,"0.10.1"))
    release["normativeChange"] = False
    assert check_identity(release,source,index,status,"0.10.1") == []


def test_maintenance_cannot_cross_minor_line_without_new_edition():
    release,source,index,status,_ = proposed_new_edition()
    release.update({"version":"0.11.0", "normativeVersion":"0.11.0", "candidateBaseline":"0.11.0",
                    "normativeChange":False})
    status["project"]["normative_baseline"] = "0.11.0"
    index = index.replace("**Current Candidate distribution and implementation kit:** v0.10.0",
                          "**Current Candidate distribution and implementation kit:** v0.11.0")
    assert any("crosses the normative edition minor line" in x for x in check_identity(release,source,index,status,"0.11.0"))
