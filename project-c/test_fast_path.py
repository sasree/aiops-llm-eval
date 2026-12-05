# Project C — Fast path test (2026-12-01)
# Save as project-c/test_fast_path.py in aiops-llm-eval, then run:
#   py -m pytest project-c/test_fast_path.py -v
# Tests the deterministic skeleton on the synthetic PVT log 01 only.
# No LLM, zero tokens. Synthetic data only.

from pathlib import Path

from fast_path import find_failing_stage, compact_log, match_signature

LOG = Path(__file__).parent / "pvt-log-01.log"


def test_failing_stage_is_3():
    lines = LOG.read_text(encoding="utf-8").splitlines()
    stage_num, stage_name = find_failing_stage(lines)
    assert stage_num == 3
    assert stage_name == "apply-patch"


def test_compacted_log_keeps_only_stage_3():
    lines = LOG.read_text(encoding="utf-8").splitlines()
    compacted = compact_log(lines, 3)
    assert len(compacted) == 4
    assert all("STAGE 3/6" in line for line in compacted)


def test_signature_is_patch_checksum_mismatch():
    lines = LOG.read_text(encoding="utf-8").splitlines()
    compacted = compact_log(lines, 3)
    sig = match_signature(compacted)
    assert sig is not None
    assert sig["id"] == "PATCH_CHECKSUM_MISMATCH"
    assert "Regenerate the patch file" in sig["next_action"]


def test_citations_are_exact_log_lines():
    lines = LOG.read_text(encoding="utf-8").splitlines()
    compacted = compact_log(lines, 3)
    errors = [l for l in compacted if "ERROR" in l]
    assert len(errors) == 2
    assert any("PATCH_APPLY_FAILED checksum mismatch" in l for l in errors)
    assert any("failed verification, aborting apply" in l for l in errors)