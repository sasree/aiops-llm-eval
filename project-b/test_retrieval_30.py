# Project B — Retrieval test, all 30 questions (2026-11-30)
# Save as project-b/test_retrieval_30.py in aiops-llm-eval, then run:
#   py -m pytest project-b/test_retrieval_30.py -v
# No API key, no LLM needed. It scores retrieval only:
# did the retriever pull the right runbook chunk?
# Run this FIRST, before the generation run for Q11-Q30.
# Synthetic data only. No real SL1 logs, Jira IDs, or hostnames.

import re

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "what", "which", "who",
    "should", "you", "do", "does", "did", "if", "it", "its", "in", "on",
    "for", "to", "of", "and", "or", "not", "with", "after", "before",
    "first", "then", "how", "much", "where", "when", "that", "this",
    "be", "both", "must", "will", "can", "than", "more", "one", "only",
}

RUNBOOKS = [
    {"id": "B-RB-01", "text": "Collector fails to register check registration token first tokens valid 24 hours expired re-issue new token restart collector do not redeploy stack registration failure"},
    {"id": "B-RB-02", "text": "Stack status after deploy run stack-status check expect all 4 services UP one service DOWN restart only that service do not redeploy whole stack single DOWN service"},
    {"id": "B-RB-03", "text": "BDD test run default timeout 120 minutes run exceeds check hung test job kill hung job rerun only failed suite do not rerun full suite"},
    {"id": "B-RB-04", "text": "Build fails DISK_FULL build host less than 10 GB free clear tmp build-cache free space rerun build do not delete source checkout"},
    {"id": "B-RB-05", "text": "AMI build needs base image A-2026-11-build-1042 base image missing build fails re-pull base image rebuild do not change build script"},
    {"id": "B-RB-06", "text": "Slack notification fails after BVT completion message does not arrive Slack check Slack webhook URL pipeline config expired wrong replace current webhook URL rerun only notification step do not rerun full BVT"},
    {"id": "B-RB-07", "text": "Test data reset fails before BDD run check test database backup file test-data-backup-2026-11-01-sql exists missing restore backup store rerun reset do not run BDD tests stale test data"},
    {"id": "B-RB-08", "text": "Collector log file too large collector stops writing logs check log file size limit 500 MB file over 500 MB rotate logs restart collector do not delete current log file before rotating"},
    {"id": "B-RB-09", "text": "Jenkins build queue stuck build sits Jenkins queue more than 30 minutes no agent picking up check at least one build agent online all agents offline restart one agent queued build will start do not create duplicate build"},
    {"id": "B-RB-10", "text": "Version mismatch test code vs stack BDD tests fail version mismatch error check version file test code stack must both be A-2026-11-build-1042 stack older version upgrade stack first rerun tests do not change test code match old stack"},
    {"id": "B-RB-11", "text": "Build fails Git checkout step check workspace first workspace may be stale clean workspace rerun checkout do not delete repository"},
    {"id": "B-RB-12", "text": "Playwright UI tests fail to start check browser version Playwright needs browser version 1-49 browser older update browser rerun UI tests do not change test code"},
    {"id": "B-RB-13", "text": "Collector connects sends no data check region collector config region must be us-east-1 wrong correct region restart collector do not redeploy stack"},
    {"id": "B-RB-14", "text": "AMI build default timeout 90 minutes build exceeds check slow package download cancel build rerun build do not increase timeout"},
    {"id": "B-RB-15", "text": "Grafana dashboard shows no data after BVT run check Grafana data source first data source disconnected reconnect refresh dashboard do not rerun BVT"},
    {"id": "B-RB-16", "text": "No Xray test plan created after preparing stacks check Jira connection Jira API token must be valid token expired renew token rerun only prepare step do not rerun full BVT"},
    {"id": "B-RB-17", "text": "BDD test fails test data already exists check test data reset step reset must run before BDD suite skipped run reset rerun only failed suite do not delete test database"},
    {"id": "B-RB-18", "text": "Deploy fails Terraform state lock check who holds lock lock held 15 minutes wait lock release rerun deploy do not force-unlock state"},
    {"id": "B-RB-19", "text": "Stack health check collector heartbeat missing check collector service heartbeat sent every 60 seconds service stopped start collector service wait 60 seconds do not restart whole stack"},
    {"id": "B-RB-20", "text": "Build fails ISO checksum mismatch check ISO file expected checksum build manifest file corrupt rebuild ISO verify checksum again do not deploy corrupt ISO"},
    {"id": "B-RB-21", "text": "Parallel BDD workers fail port conflict check worker ports each worker different port starting 8000 two workers share port change one worker port rerun workers do not run workers one by one"},
    {"id": "B-RB-22", "text": "Database migration fails before BDD run check migration version migration must be version 42 database version 41 run migration 42 rerun reset do not run BDD tests old schema"},
    {"id": "B-RB-23", "text": "Collector fails connect certificate error check certificate expiry certificates valid 365 days expired renew certificate restart collector do not disable certificate checks"},
    {"id": "B-RB-24", "text": "Jenkins pipeline fails login step check Jenkins credential credentials valid 90 days expired rotate credential Jenkins rerun pipeline do not hard-code password"},
    {"id": "B-RB-25", "text": "Playwright test fails waiting element check element selector default wait 30 seconds selector wrong fix selector rerun only failed test do not increase wait 120 seconds"},
    {"id": "B-RB-26", "text": "Collector upgrade fails check upgrade log previous version kept rollback roll back previous version restart collector do not retry upgrade immediately"},
    {"id": "B-RB-27", "text": "BVT report missing Xray test IDs check report step report must include Xray ID each test IDs missing regenerate report test results do not rerun BDD suite"},
    {"id": "B-RB-28", "text": "AWS deploy fails quota limit error check AWS service quota limit 20 instances limit reached request quota increase rerun deploy do not delete running instances"},
    {"id": "B-RB-29", "text": "BDD tests start before stack ready check stack-ready check check must pass before BDD starts wait stack-ready check pass start BDD run do not skip check"},
    {"id": "B-RB-30", "text": "BDD test run finishes test log file missing check log path logs written var log bvt test-log path wrong correct log path rerun only report step do not rerun full BDD suite"},
]

QUESTIONS = [
    {"q": "A collector fails to register. What is the most likely cause, and the fix?", "expected": "B-RB-01"},
    {"q": "After a deploy, the stack-status check shows one service DOWN. What should you do first?", "expected": "B-RB-02"},
    {"q": "A BDD test run times out. What is the default timeout, and what should you rerun?", "expected": "B-RB-03"},
    {"q": "A build fails with DISK_FULL. How much free space is needed, and where should you clear space?", "expected": "B-RB-04"},
    {"q": "An AMI build fails because the base image is missing. Which base image is needed, and what is the fix?", "expected": "B-RB-05"},
    {"q": "The BVT finishes but no message arrives in Slack. What should you check first, and what should you rerun?", "expected": "B-RB-06"},
    {"q": "The test data reset fails before a BDD run. Which backup file should exist, and what if it is missing?", "expected": "B-RB-07"},
    {"q": "A collector stops writing logs. What is the log size limit, and what should you do?", "expected": "B-RB-08"},
    {"q": "A build sits in the Jenkins queue for more than 30 minutes. What should you check, and what should you not do?", "expected": "B-RB-09"},
    {"q": "BDD tests fail with a version mismatch error. Which version must both test code and stack be on, and what should you fix first?", "expected": "B-RB-10"},
    {"q": "A build fails at the Git checkout step. What should you check first, and what should you do?", "expected": "B-RB-11"},
    {"q": "Playwright UI tests fail to start. Which browser version is needed, and what should you do?", "expected": "B-RB-12"},
    {"q": "A collector connects but sends no data. What should you check, and what is the correct value?", "expected": "B-RB-13"},
    {"q": "An AMI build times out. What is the default timeout, and what should you do?", "expected": "B-RB-14"},
    {"q": "The Grafana dashboard shows no data after a BVT run. What should you check first, and what should you do?", "expected": "B-RB-15"},
    {"q": "No Xray test plan is created after preparing stacks. What should you check, and what should you do?", "expected": "B-RB-16"},
    {"q": "A BDD test fails because test data already exists. What was missed, and what should you rerun?", "expected": "B-RB-17"},
    {"q": "A deploy fails with a Terraform state lock. How long is the lock held, and what should you do?", "expected": "B-RB-18"},
    {"q": "The stack health check shows a collector heartbeat missing. How often is the heartbeat sent, and what should you do?", "expected": "B-RB-19"},
    {"q": "A build fails with an ISO checksum mismatch. Where is the expected checksum, and what should you do?", "expected": "B-RB-20"},
    {"q": "Parallel BDD workers fail with a port conflict. What port do workers start at, and what should you do?", "expected": "B-RB-21"},
    {"q": "A database migration fails before a BDD run. Which migration version is needed, and what should you do?", "expected": "B-RB-22"},
    {"q": "A collector fails to connect with a certificate error. How long are certificates valid, and what should you do?", "expected": "B-RB-23"},
    {"q": "A Jenkins pipeline fails at the login step. How long are Jenkins credentials valid, and what should you do?", "expected": "B-RB-24"},
    {"q": "A Playwright test fails waiting for an element. What is the default wait, and what should you check?", "expected": "B-RB-25"},
    {"q": "A collector upgrade fails. What is kept for rollback, and what should you do?", "expected": "B-RB-26"},
    {"q": "The BVT report is missing Xray test IDs. What should the report include, and what should you do?", "expected": "B-RB-27"},
    {"q": "An AWS deploy fails with a quota limit error. What is the limit, and what should you do?", "expected": "B-RB-28"},
    {"q": "BDD tests start before the stack is ready. What must pass first, and what should you do?", "expected": "B-RB-29"},
    {"q": "A BDD test run finishes but the test log file is missing. Where are logs written, and what should you do?", "expected": "B-RB-30"},
]


def tokens(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return {w for w in words if w not in STOPWORDS}


def retrieve(question, top_k=3):
    q_tokens = tokens(question)
    scored = []
    for rb in RUNBOOKS:
        overlap = len(q_tokens & tokens(rb["text"]))
        scored.append((overlap, rb["id"]))
    scored.sort(reverse=True)
    return [rb_id for _, rb_id in scored[:top_k]]


def test_retrieval_top1():
    correct = 0
    for item in QUESTIONS:
        top1 = retrieve(item["q"], top_k=1)[0]
        if top1 == item["expected"]:
            correct += 1
        else:
            print(f"Top-1 miss: {item['q']} -> {top1}, expected {item['expected']}")
    print(f"\nTop-1: {correct}/{len(QUESTIONS)} = {correct / len(QUESTIONS):.0%}")
    assert correct >= 24, f"Top-1 only {correct}/30, expected at least 24/30"


def test_retrieval_top3():
    correct = 0
    for item in QUESTIONS:
        top3 = retrieve(item["q"], top_k=3)
        if item["expected"] in top3:
            correct += 1
        else:
            print(f"Missed in top-3: {item['q']} -> {top3}, expected {item['expected']}")
    print(f"Top-3: {correct}/{len(QUESTIONS)} = {correct / len(QUESTIONS):.0%}")
    assert correct >= 28, f"Top-3 only {correct}/30, expected at least 28/30"


if __name__ == "__main__":
    test_retrieval_top1()
    test_retrieval_top3()
    print("Retrieval test done.")
