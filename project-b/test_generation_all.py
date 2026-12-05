# Project B — Generation check, all 10 questions (2026-11-26)
# Save as project-b/test_generation_all.py in aiops-llm-eval, then run:
#   py project-b/test_generation_all.py
# Needs Ollama running locally with llama3.1:8b, as in Project A.
# Each question is given its correct runbook chunk as context (gold context),
# so this tests generation faithfulness, not retrieval.
# No API key needed. Synthetic data only.

import json
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.1:8b"

CASES = [
    {
        "id": "Q1",
        "question": "A collector fails to register. What is the most likely cause, and the fix?",
        "context": "If a collector fails to register, check the registration token first. Tokens are valid for 24 hours. If expired, re-issue a new token and restart the collector. Do not redeploy the stack for a registration failure.",
        "keywords": ["token", "expired", "re-issue", "restart"],
    },
    {
        "id": "Q2",
        "question": "After a deploy, the stack-status check shows one service DOWN. What should you do first?",
        "context": "After a deploy, run the stack-status check. Expect all 4 services UP. If one service is DOWN, restart only that service. Do not redeploy the whole stack for a single DOWN service.",
        "keywords": ["restart", "DOWN", "service"],
    },
    {
        "id": "Q3",
        "question": "A BDD test run times out. What is the default timeout, and what should you rerun?",
        "context": "A BDD test run has a default timeout of 120 minutes. If a run exceeds it, check for a hung test job, kill the hung job, and rerun only the failed suite. Do not rerun the full suite.",
        "keywords": ["120", "hung", "failed"],
    },
    {
        "id": "Q4",
        "question": "A build fails with DISK_FULL. How much free space is needed, and where should you clear space?",
        "context": "A build fails with DISK_FULL when the build host has less than 10 GB free. Clear /tmp/build-cache to free space, then rerun the build. Do not delete the source checkout.",
        "keywords": ["10", "GB", "build-cache"],
    },
    {
        "id": "Q5",
        "question": "An AMI build fails because the base image is missing. Which base image is needed, and what is the fix?",
        "context": "An AMI build needs base image A-2026.11-build-1042. If that base image is missing, the build fails. Re-pull the base image, then rebuild. Do not change the build script.",
        "keywords": ["base image", "re-pull", "rebuild"],
    },
    {
        "id": "Q6",
        "question": "The BVT finishes but no message arrives in Slack. What should you check first, and what should you rerun?",
        "context": "If the BVT completion message does not arrive in Slack, check the Slack webhook URL in the pipeline config first. If the URL is expired or wrong, replace it with the current webhook URL and rerun only the notification step. Do not rerun the full BVT.",
        "keywords": ["webhook", "notification", "rerun"],
    },
    {
        "id": "Q7",
        "question": "The test data reset fails before a BDD run. Which backup file should exist, and what if it is missing?",
        "context": "If the test data reset fails before a BDD run, check that the test database backup file test-data-backup-2026-11-01.sql exists. If it is missing, restore it from the backup store, then rerun the reset. Do not run BDD tests on stale test data.",
        "keywords": ["backup", "restore", "reset"],
    },
    {
        "id": "Q8",
        "question": "A collector stops writing logs. What is the log size limit, and what should you do?",
        "context": "If a collector stops writing logs, check the log file size. The limit is 500 MB. If the file is over 500 MB, rotate the logs and restart the collector. Do not delete the current log file before rotating it.",
        "keywords": ["500", "rotate", "restart"],
    },
    {
        "id": "Q9",
        "question": "A build sits in the Jenkins queue for more than 30 minutes. What should you check, and what should you not do?",
        "context": "If a build sits in the Jenkins queue for more than 30 minutes with no agent picking it up, check that at least one build agent is online. If all agents are offline, restart one agent, then the queued build will start. Do not create a duplicate build.",
        "keywords": ["agent", "online", "duplicate"],
    },
    {
        "id": "Q10",
        "question": "BDD tests fail with a version mismatch error. Which version must both test code and stack be on, and what should you fix first?",
        "context": "If BDD tests fail with a version mismatch error, check the version file. The test code and the stack must both be on A-2026.11-build-1042. If the stack is on an older version, upgrade the stack first, then rerun the tests. Do not change the test code to match the old stack.",
        "keywords": ["A-2026", "upgrade", "stack"],
    },
]


def ask_ollama(question, context):
    prompt = (
        "You are a BVT triage helper. Answer in 2-3 sentences, using ONLY the runbook context below. "
        "Do not add causes or steps that are not in the context.\n\n"
        f"Runbook context:\n{context}\n\n"
        f"Question: {question}\nAnswer:"
    )
    data = json.dumps({
        "model": MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0},
    }).encode("utf-8")
    req = urllib.request.Request(
        OLLAMA_URL, data=data, headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        result = json.loads(resp.read().decode("utf-8"))
    return result.get("response", "").strip()


if __name__ == "__main__":
    full_pass = 0
    for case in CASES:
        print(f"\n{case['id']}: {case['question']}")
        try:
            answer = ask_ollama(case["question"], case["context"])
        except Exception as e:
            print(f"Ollama call failed: {e}")
            print("Check Ollama is running, and run: ollama list")
            break
        print("Answer:", answer)
        found = [k for k in case["keywords"] if k.lower() in answer.lower()]
        missing = [k for k in case["keywords"] if k.lower() not in answer.lower()]
        print(f"Keywords: {len(found)}/{len(case['keywords'])} — found {found}, missing {missing}")
        if not missing:
            full_pass += 1
    print(f"\nSummary: {full_pass}/{len(CASES)} answers had all expected keywords.")
