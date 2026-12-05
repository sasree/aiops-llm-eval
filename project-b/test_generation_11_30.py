# Project B — Generation check, Q11-Q30 only (2026-11-30)
# Save as project-b/test_generation_11_30.py in aiops-llm-eval, then run:
#   py project-b/test_generation_11_30.py
# Needs Ollama running locally with llama3.1:8b, as in Project A.
# Each question is given its correct runbook chunk as context (gold context),
# so this tests generation faithfulness, not retrieval.
# Q1-Q10 were already run 2026-11-30: 9/10, Q3 missed 'hung'.
# This is the expansion batch only — 20 new questions, about 4 minutes.
# No API key needed. Synthetic data only.

import json
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.1:8b"

CASES = [
    {"id": "Q11", "question": "A build fails at the Git checkout step. What should you check first, and what should you do?", "context": "If a build fails at the Git checkout step, check the workspace first. The workspace may be stale. Clean the workspace, then rerun the checkout. Do not delete the repository.", "keywords": ["workspace", "clean", "checkout"]},
    {"id": "Q12", "question": "Playwright UI tests fail to start. Which browser version is needed, and what should you do?", "context": "If Playwright UI tests fail to start, check the browser version. Playwright needs browser version 1.49. If the browser is older, update the browser, then rerun the UI tests. Do not change the test code.", "keywords": ["1.49", "browser", "update"]},
    {"id": "Q13", "question": "A collector connects but sends no data. What should you check, and what is the correct value?", "context": "If a collector connects but sends no data, check the region in the collector config. The region must be us-east-1. If it is wrong, correct the region and restart the collector. Do not redeploy the stack.", "keywords": ["us-east-1", "region", "restart"]},
    {"id": "Q14", "question": "An AMI build times out. What is the default timeout, and what should you do?", "context": "An AMI build has a default timeout of 90 minutes. If a build exceeds it, check for a slow package download, cancel the build, and rerun the build. Do not increase the timeout.", "keywords": ["90", "cancel", "rerun"]},
    {"id": "Q15", "question": "The Grafana dashboard shows no data after a BVT run. What should you check first, and what should you do?", "context": "If the Grafana dashboard shows no data after a BVT run, check the Grafana data source first. If the data source is disconnected, reconnect it and refresh the dashboard. Do not rerun the BVT.", "keywords": ["data source", "reconnect", "refresh"]},
    {"id": "Q16", "question": "No Xray test plan is created after preparing stacks. What should you check, and what should you do?", "context": "If no Xray test plan is created after preparing stacks, check the Jira connection. The Jira API token must be valid. If the token is expired, renew the token and rerun only the prepare step. Do not rerun the full BVT.", "keywords": ["Jira", "token", "prepare"]},
    {"id": "Q17", "question": "A BDD test fails because test data already exists. What was missed, and what should you rerun?", "context": "If a BDD test fails because test data already exists, check the test data reset step. The reset must run before the BDD suite. If it was skipped, run the reset, then rerun only the failed suite. Do not delete the test database.", "keywords": ["reset", "failed", "suite"]},
    {"id": "Q18", "question": "A deploy fails with a Terraform state lock. How long is the lock held, and what should you do?", "context": "If a deploy fails with a Terraform state lock, check who holds the lock. The lock is held for 15 minutes. Wait for the lock to release, then rerun the deploy. Do not force-unlock the state.", "keywords": ["lock", "15", "deploy"]},
    {"id": "Q19", "question": "The stack health check shows a collector heartbeat missing. How often is the heartbeat sent, and what should you do?", "context": "If the stack health check shows a collector heartbeat missing, check the collector service. The heartbeat is sent every 60 seconds. If the service is stopped, start the collector service and wait 60 seconds. Do not restart the whole stack.", "keywords": ["heartbeat", "60", "service"]},
    {"id": "Q20", "question": "A build fails with an ISO checksum mismatch. Where is the expected checksum, and what should you do?", "context": "If a build fails with an ISO checksum mismatch, check the ISO file. The expected checksum is in the build manifest. If the file is corrupt, rebuild the ISO, then verify the checksum again. Do not deploy the corrupt ISO.", "keywords": ["checksum", "manifest", "rebuild"]},
    {"id": "Q21", "question": "Parallel BDD workers fail with a port conflict. What port do workers start at, and what should you do?", "context": "If parallel BDD workers fail with a port conflict, check the worker ports. Each worker must use a different port, starting at 8000. If two workers share a port, change one worker port and rerun the workers. Do not run the workers one by one.", "keywords": ["port", "8000", "worker"]},
    {"id": "Q22", "question": "A database migration fails before a BDD run. Which migration version is needed, and what should you do?", "context": "If a database migration fails before a BDD run, check the migration version. The migration must be version 42. If the database is on version 41, run migration 42, then rerun the reset. Do not run BDD tests on the old schema.", "keywords": ["migration", "42", "schema"]},
    {"id": "Q23", "question": "A collector fails to connect with a certificate error. How long are certificates valid, and what should you do?", "context": "If a collector fails to connect with a certificate error, check the certificate expiry. Certificates are valid for 365 days. If expired, renew the certificate and restart the collector. Do not disable certificate checks.", "keywords": ["certificate", "365", "renew"]},
    {"id": "Q24", "question": "A Jenkins pipeline fails at the login step. How long are Jenkins credentials valid, and what should you do?", "context": "If a Jenkins pipeline fails at the login step, check the Jenkins credential. Credentials are valid for 90 days. If expired, rotate the credential in Jenkins and rerun the pipeline. Do not hard-code the password.", "keywords": ["credential", "90", "rotate"]},
    {"id": "Q25", "question": "A Playwright test fails waiting for an element. What is the default wait, and what should you check?", "context": "If a Playwright test fails waiting for an element, check the element selector. The default wait is 30 seconds. If the selector is wrong, fix the selector and rerun only the failed test. Do not increase the wait to 120 seconds.", "keywords": ["selector", "30", "failed"]},
    {"id": "Q26", "question": "A collector upgrade fails. What is kept for rollback, and what should you do?", "context": "If a collector upgrade fails, check the upgrade log. The previous version is kept for rollback. Roll back to the previous version, then restart the collector. Do not retry the upgrade immediately.", "keywords": ["rollback", "previous", "restart"]},
    {"id": "Q27", "question": "The BVT report is missing Xray test IDs. What should the report include, and what should you do?", "context": "If the BVT report is missing Xray test IDs, check the report step. The report must include the Xray ID for each test. If IDs are missing, regenerate the report from the test results. Do not rerun the BDD suite.", "keywords": ["Xray", "regenerate", "report"]},
    {"id": "Q28", "question": "An AWS deploy fails with a quota limit error. What is the limit, and what should you do?", "context": "If an AWS deploy fails with a quota limit error, check the AWS service quota. The limit is 20 instances. If the limit is reached, request a quota increase, then rerun the deploy. Do not delete running instances.", "keywords": ["quota", "20", "instances"]},
    {"id": "Q29", "question": "BDD tests start before the stack is ready. What must pass first, and what should you do?", "context": "If BDD tests start before the stack is ready, check the stack-ready check. The check must pass before BDD starts. Wait for the stack-ready check to pass, then start the BDD run. Do not skip the check.", "keywords": ["stack-ready", "wait", "check"]},
    {"id": "Q30", "question": "A BDD test run finishes but the test log file is missing. Where are logs written, and what should you do?", "context": "If a BDD test run finishes but the test log file is missing, check the log path. Logs are written to /var/log/bvt/test.log. If the path is wrong, correct the log path and rerun only the report step. Do not rerun the full BDD suite.", "keywords": ["test.log", "log path", "report"]},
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
    print("Combined with Q1-Q10 (9/10), that gives the 30-question total.")
