from pathlib import Path
import json
import sys
import pytest
from helpers import make_wordbench_run, make_inputs, dump
from semantik_runtime_orchestrator.bundle import prepare_candidate, validate_inputs
from semantik_runtime_orchestrator.config import ExternalCommand, SAConfig
from semantik_runtime_orchestrator.errors import OrchestratorError
from semantik_runtime_orchestrator.release import write_release_metadata
from semantik_runtime_orchestrator.sa import run_conformance
from semantik_runtime_orchestrator.wordbench import inspect_wordbench_release

def make_bundle(tmp_path: Path, *, extension_capabilities=()):
    wordbench = inspect_wordbench_release(make_wordbench_run(tmp_path / "wb"))
    bridge, lexicon, profile, suite = make_inputs(tmp_path / "in")
    return prepare_candidate(
        staging_root=tmp_path / "stage",
        release=wordbench,
        runtime_set_id="rt1",
        language="sq",
        profile_id="sa-core-1",
        concrete="SAGrammarSqi",
        bridge=bridge,
        lexicon=lexicon,
        capability_profile=profile,
        conformance_suite=suite,
        contract_version="1.0",
        pgf_selector=None,
        extension_capabilities=extension_capabilities,
    )

def test_candidate_byte_preserving(tmp_path: Path):
    b=make_bundle(tmp_path); assert b.pgf_path.read_bytes()==b"PGF-0"; assert (b.root/"pipeline.lock.json").is_file()

def test_evidence_identity_required(tmp_path: Path):
    b=make_bundle(tmp_path); ev=dump(tmp_path/"ev.json",{"passed":True})
    cfg=SAConfig(None,ev,ExternalCommand((sys.executable,"-c","pass")))
    with pytest.raises(OrchestratorError) as e: run_conformance(b,cfg)
    assert e.value.failure.code=="SRO-SA-004"

def test_evidence_identity_mismatch(tmp_path: Path):
    b=make_bundle(tmp_path); ev=dump(tmp_path/"ev.json",{"passed":True,"runtime_set_id":"x","language":"sq","profile_id":"sa-core-1"})
    cfg=SAConfig(None,ev,ExternalCommand((sys.executable,"-c","pass")))
    with pytest.raises(OrchestratorError) as e: run_conformance(b,cfg)
    assert e.value.failure.code=="SRO-SA-005"

def test_accepts_sa_capability_profile_identity(tmp_path):
    b=make_bundle(tmp_path);ev=dump(tmp_path/'ev.json',{'passed':True,'runtime_set_id':'rt1','language':'sq','capability_profile':'sa-core-1'})
    report,_=run_conformance(b,SAConfig(None,ev,ExternalCommand((sys.executable,'-c','pass'))))
    assert report['profile_id']=='sa-core-1'

def test_rejects_conflicting_profile_aliases(tmp_path):
    b=make_bundle(tmp_path);ev=dump(tmp_path/'ev.json',{'passed':True,'runtime_set_id':'rt1','language':'sq','profile_id':'sa-core-1','capability_profile':'foreign-1'})
    with pytest.raises(OrchestratorError):run_conformance(b,SAConfig(None,ev,ExternalCommand((sys.executable,'-c','pass'))))


@pytest.mark.parametrize("extensions", [(), ("clause.transitive_event",)])
def test_extensions_follow_candidate_to_scoped_release_metadata(tmp_path, extensions):
    bundle = make_bundle(tmp_path, extension_capabilities=extensions)
    lock = json.loads((bundle.root / "pipeline.lock.json").read_text(encoding="utf-8"))
    dump(bundle.evidence_path, {"passed": True})
    write_release_metadata(bundle, sa_version_range=">=1,<2", contract_version="1.0")
    capabilities = json.loads((bundle.root / "capabilities.json").read_text(encoding="utf-8"))
    profile = capabilities["languages"]["sq"]["profiles"][0]

    assert profile["profile_id"] == "sa-core-1"
    assert lock.get("extension_capabilities") == profile.get("extension_capabilities") == (list(extensions) or None)
    assert "extension_capabilities" not in capabilities


def test_rejects_extension_not_in_bridge(tmp_path):
    bridge, lexicon, profile, suite = make_inputs(tmp_path / "inputs")
    with pytest.raises(OrchestratorError) as exc:
        validate_inputs(
            bridge,
            lexicon,
            profile,
            suite,
            contract_version="1.0",
            expected_profile_id="sa-core-1",
            extension_capabilities=("clause.passive_event",),
        )
    assert exc.value.failure.code == "SRO-IN-008"
