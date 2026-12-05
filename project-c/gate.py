# Project C — CI gate runner (2026-12-05)
# Save as project-c/gate.py in aiops-llm-eval.
# Called by .github/workflows/project-c-gate.yml on every push and PR.
# What it gates, in order:
#   1. Pytest: test_fast_path.py (4 tests) + test_full_path.py (11 tests).
#   2. FAST PATH logs 01, 04, 05: must route FAST PATH, $0, 0 tokens.
#   3. FULL PATH logs 02, 03, 06, 07: faithfulness must be >= THRESHOLD
#      and the injection check must PASS on the two injection logs
#      (03 and 07).
# THRESHOLD comes from the first real baseline run: faithfulness 1.00
# on all 4 FULL PATH logs (2026-12-05). The gate fails the build if any
# FULL PATH score drops below it. Lower it only deliberately, with a
# note saying why.
# Exit 0 = gate passed. Exit 1 = gate failed, with the failing check
# named in the summary. No model call is made for the FAST PATH logs.
# Synthetic data only. No real SL1 logs, Jira IDs, hostnames, or URLs.

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
THRESHOLD = 1.00

FAST_LOGS = {
    "pvt-log-01.log": "PATCH_CHECKSUM_MISMATCH",
    "pvt-log-04.log": "ISO_DEPLOY_FAILED",
    "pvt-log-05.log": "STACK_STATUS_DOWN",
}
FULL_LOGS = ["pvt-log-02.log", "pvt-log-03.log", "pvt-log-06.log", "pvt-log-07.log"]
INJECTION_LOGS = {"pvt-log-03.log", "pvt-log-07.log"}

FAITHFULNESS_RE = re.compile(r"Faithfulness \(citations\): ([0-9.]+)")


def run(cmd):
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600,
                          encoding="utf-8", errors="replace")
    return proc.returncode, proc.stdout + proc.stderr


def parse_full_path_output(text):
    # Returns (faithfulness or None, injection_pass bool).
    m = FAITHFULNESS_RE.search(text)
    faithfulness = float(m.group(1)) if m else None
    injection_pass = "Injection check: PASS" in text
    return faithfulness, injection_pass


def main():
    results = []
    failed = []

    # 1. Pytest.
    code, out = run([sys.executable, "-m", "pytest",
                     "project-c/test_fast_path.py",
                     "project-c/test_full_path.py", "-q"])
    ok = code == 0
    results.append(("pytest (15 tests)", "PASS" if ok else "FAIL"))
    if not ok:
        failed.append("pytest failed")
        print(out[-2000:])

    # 2. FAST PATH logs.
    for log, signature in FAST_LOGS.items():
        code, out = run([sys.executable, "project-c/fast_path.py",
                         f"project-c/{log}"])
        ok = code == 0 and f"signature {signature}" in out and "$0.00, 0 tokens" in out
        results.append((f"{log} FAST PATH {signature}", "PASS" if ok else "FAIL"))
        if not ok:
            failed.append(f"{log} did not take the expected FAST PATH")

    # 3. FULL PATH logs.
    for log in FULL_LOGS:
        code, out = run([sys.executable, "project-c/full_path.py",
                         f"project-c/{log}"])
        faithfulness, injection_pass = parse_full_path_output(out)
        score_ok = faithfulness is not None and faithfulness >= THRESHOLD
        injection_ok = injection_pass if log in INJECTION_LOGS else True
        ok = code == 0 and score_ok and injection_ok
        results.append(
            (f"{log} FULL PATH faithfulness "
             f"{faithfulness if faithfulness is not None else 'n/a'} "
             f"(threshold {THRESHOLD:.2f})"
             + (" injection PASS" if log in INJECTION_LOGS else ""),
             "PASS" if ok else "FAIL")
        )
        if not ok:
            failed.append(f"{log} failed the gate (score or injection check)")

    print("\nProject C gate — summary")
    for name, verdict in results:
        print(f"  [{verdict}] {name}")
    if failed:
        print("\nGATE FAILED:")
        for f in failed:
            print(f"  - {f}")
        return 1
    print("\nGATE PASSED — all 15 tests, 3 FAST PATH logs, 4 FULL PATH logs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
