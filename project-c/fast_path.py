# Project C — Fast version, deterministic skeleton (2026-12-01)
# Save as project-c/fast_path.py in aiops-llm-eval, then run:
#   py project-c/fast_path.py project-c/pvt-log-01.log
# Steps 1-4 only, no LLM, zero tokens:
#   1. Find the failing stage from the log (never guess a build URL).
#   2. Compact the log: keep only the failing stage's lines.
#   3. Known-failure matcher: curated regex signatures over the compacted log.
#      A full match ends analysis on the FAST PATH.
#   4. FAST PATH output: signature + confirming command + exact citations
#      + cost report ($0 / zero tokens).
# If no signature matches, it stops and says FULL PATH needed — it does
# not guess a cause, and it does not call a model in this fast version.
# Synthetic data only. No real SL1 logs, Jira IDs, hostnames, or build URLs.

import re
import sys
from pathlib import Path

# Curated known failures. Each entry: signature id, regex, known cause,
# next action, and the one confirming command.
SIGNATURES = [
    {
        "id": "PATCH_CHECKSUM_MISMATCH",
        "pattern": r"PATCH_APPLY_FAILED.*checksum mismatch",
        "cause": "Patch file failed checksum verification.",
        "next_action": "Regenerate the patch file (Stage 2) and re-run; do not retry the apply with the same file.",
        "confirming_command": "Re-run the patch checksum verification on pvt-patch-1042-to-1043.bin and confirm it still mismatches.",
    },
    {
        "id": "ISO_DEPLOY_FAILED",
        "pattern": r"deploy-iso.*FAILED",
        "cause": "ISO deploy failed.",
        "next_action": "Check the deploy-iso error lines, then redeploy the ISO.",
        "confirming_command": "Re-check the deploy-iso stage lines in the log.",
    },
    {
        "id": "STACK_STATUS_DOWN",
        "pattern": r"stack-status.*DOWN",
        "cause": "A stack service is DOWN after deploy.",
        "next_action": "Restart only the DOWN service; do not redeploy the whole stack.",
        "confirming_command": "Re-run the stack-status check and confirm which service is DOWN.",
    },
]

STAGE_FAILED_RE = re.compile(r"STAGE (\d)/6 (\S+) FAILED")
BUILD_FAILED_RE = re.compile(r"BUILD FAILED at stage (\d)/6 ([a-z-]+)")


def find_failing_stage(lines):
    for line in lines:
        m = BUILD_FAILED_RE.search(line)
        if m:
            return int(m.group(1)), m.group(2)
    for line in lines:
        m = STAGE_FAILED_RE.search(line)
        if m:
            return int(m.group(1)), m.group(2)
    return None, None


def compact_log(lines, stage_num):
    # Keep only lines from the failing stage.
    return [l for l in lines if f"STAGE {stage_num}/6" in l]


def match_signature(compacted_lines):
    text = "\n".join(compacted_lines)
    for sig in SIGNATURES:
        if re.search(sig["pattern"], text):
            return sig
    return None


def main(log_path):
    lines = Path(log_path).read_text(encoding="utf-8").splitlines()
    stage_num, stage_name = find_failing_stage(lines)
    if stage_num is None:
        print("No failing stage found. Stop — do not guess a cause.")
        return 1
    print(f"Failing stage: {stage_num}/6 {stage_name}")
    compacted = compact_log(lines, stage_num)
    print(f"Compacted log: {len(compacted)} lines kept from stage {stage_num}/6 (from {len(lines)} total lines)")
    sig = match_signature(compacted)
    if sig is None:
        print("Path: FULL PATH needed — no known-failure signature matched.")
        print("Stop here in the fast version. Do not guess a cause.")
        return 0
    print(f"Path: FAST PATH — signature {sig['id']}")
    print(f"Root cause: {sig['cause']}")
    print(f"Next action: {sig['next_action']}")
    print(f"Confirming command: {sig['confirming_command']}")
    print("Citations (exact log lines):")
    for line in compacted:
        if "ERROR" in line:
            print(f"  {line}")
    print("Cost report: $0.00, 0 tokens — deterministic path only, no model call.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: py project-c/fast_path.py project-c/pvt-log-01.log")
        raise SystemExit(2)
    raise SystemExit(main(sys.argv[1]))
