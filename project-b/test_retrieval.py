# Project B — First retrieval test (2026-11-26)
# Save as project-b/test_retrieval.py in aiops-llm-eval, then run:
#   py -m pytest project-b/test_retrieval.py -v
# No API key, no LLM needed for this first run. It scores retrieval only:
# did the retriever pull the right runbook chunk?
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
    print(f"\nTop-1: {correct}/{len(QUESTIONS)} = {correct / len(QUESTIONS):.0%}")
    assert correct >= 8, f"Top-1 only {correct}/10, expected at least 8/10"


def test_retrieval_top3():
    correct = 0
    for item in QUESTIONS:
        top3 = retrieve(item["q"], top_k=3)
        if item["expected"] in top3:
            correct += 1
        else:
            print(f"Missed in top-3: {item['q']} -> {top3}, expected {item['expected']}")
    print(f"Top-3: {correct}/{len(QUESTIONS)} = {correct / len(QUESTIONS):.0%}")
    assert correct == 10, f"Top-3 only {correct}/10, expected 10/10"


if __name__ == "__main__":
    test_retrieval_top1()
    test_retrieval_top3()
    print("Retrieval test done.")