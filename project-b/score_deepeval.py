# # Project B — DeepEval scoring, all 10 questions (2026-11-30)
# # Save as project-b/score_deepeval.py in aiops-llm-eval, then run:
# #   py project-b/score_deepeval.py
# # Uses the ACTUAL Ollama answers from the 2026-11-30 generation run
# # (9/10 full keyword pass, Q3 missed 'hung'), so it does NOT re-run
# # generation — it scores those recorded answers.
# # Judge: Ollama llama3.1:8b, local, no API key needed.
# # Needs: DeepEval 4.3.6 installed (already installed 2026-11-26),
# # and Ollama running with llama3.1:8b.
# # Metrics scored: faithfulness, answer relevancy, context precision,
# # context recall — the same four names Ragas uses, so the README rows
# # for those four get filled from this run.
# # Synthetic data only.

# from deepeval import evaluate
# from deepeval.test_case import LLMTestCase
# from deepeval.metrics import (
#     FaithfulnessMetric,
#     AnswerRelevancyMetric,
#     ContextualPrecisionMetric,
#     ContextualRecallMetric,
# )
# from deepeval.models import OllamaModel

# # One entry per question. "contexts" is the gold runbook chunk that was
# # given to the model. "actual_output" is the verbatim Ollama answer from
# # the 2026-11-30 run. "expected_output" is the known-correct answer.
# CASES = [
#     {
#         "id": "Q1",
#         "input": "A collector fails to register. What is the most likely cause, and the fix?",
#         "actual_output": "The most likely cause is an expired registration token. The fix is to re-issue a new token and restart the collector.",
#         "expected_output": "Registration token expired (24 hours). Re-issue a new token and restart the collector.",
#         "retrieval_context": ["If a collector fails to register, check the registration token first. Tokens are valid for 24 hours. If expired, re-issue a new token and restart the collector. Do not redeploy the stack for a registration failure."],
#     },
#     {
#         "id": "Q2",
#         "input": "After a deploy, the stack-status check shows one service DOWN. What should you do first?",
#         "actual_output": "Restart only the DOWN service.",
#         "expected_output": "Restart only that DOWN service. Do not redeploy the whole stack.",
#         "retrieval_context": ["After a deploy, run the stack-status check. Expect all 4 services UP. If one service is DOWN, restart only that service. Do not redeploy the whole stack for a single DOWN service."],
#     },
#     {
#         "id": "Q3",
#         "input": "A BDD test run times out. What is the default timeout, and what should you rerun?",
#         "actual_output": "The default timeout for a BDD test run is 120 minutes. If the run times out, rerun only the failed suite.",
#         "expected_output": "120 minutes. Check for a hung test job, kill the hung job, and rerun only the failed suite, not the full suite.",
#         "retrieval_context": ["A BDD test run has a default timeout of 120 minutes. If a run exceeds it, check for a hung test job, kill the hung job, and rerun only the failed suite. Do not rerun the full suite."],
#     },
#     {
#         "id": "Q4",
#         "input": "A build fails with DISK_FULL. How much free space is needed, and where should you clear space?",
#         "actual_output": "The build host needs at least 10 GB of free space. Clear space in /tmp/build-cache to free up space.",
#         "expected_output": "10 GB free needed. Clear /tmp/build-cache, then rerun the build. Do not delete the source checkout.",
#         "retrieval_context": ["A build fails with DISK_FULL when the build host has less than 10 GB free. Clear /tmp/build-cache to free space, then rerun the build. Do not delete the source checkout."],
#     },
#     {
#         "id": "Q5",
#         "input": "An AMI build fails because the base image is missing. Which base image is needed, and what is the fix?",
#         "actual_output": "The base image needed is A-2026.11-build-1042. The fix is to re-pull the base image, then rebuild.",
#         "expected_output": "Base image A-2026.11-build-1042. Re-pull it, then rebuild.",
#         "retrieval_context": ["An AMI build needs base image A-2026.11-build-1042. If that base image is missing, the build fails. Re-pull the base image, then rebuild. Do not change the build script."],
#     },
#     {
#         "id": "Q6",
#         "input": "The BVT finishes but no message arrives in Slack. What should you check first, and what should you rerun?",
#         "actual_output": "Check the Slack webhook URL in the pipeline config first. If it's expired or wrong, replace it with the current webhook URL and rerun only the notification step.",
#         "expected_output": "Check the Slack webhook URL. If expired or wrong, replace it and rerun only the notification step, not the full BVT.",
#         "retrieval_context": ["If the BVT completion message does not arrive in Slack, check the Slack webhook URL in the pipeline config first. If the URL is expired or wrong, replace it with the current webhook URL and rerun only the notification step. Do not rerun the full BVT."],
#     },
#     {
#         "id": "Q7",
#         "input": "The test data reset fails before a BDD run. Which backup file should exist, and what if it is missing?",
#         "actual_output": "The test data reset fails before a BDD run. The test database backup file \"test-data-backup-2026-11-01.sql\" should exist. If it is missing, restore it from the backup store.",
#         "expected_output": "test-data-backup-2026-11-01.sql should exist. If missing, restore it from the backup store, then rerun the reset. Do not run BDD on stale data.",
#         "retrieval_context": ["If the test data reset fails before a BDD run, check that the test database backup file test-data-backup-2026-11-01.sql exists. If it is missing, restore it from the backup store, then rerun the reset. Do not run BDD tests on stale test data."],
#     },
#     {
#         "id": "Q8",
#         "input": "A collector stops writing logs. What is the log size limit, and what should you do?",
#         "actual_output": "The log size limit is 500 MB. If the collector stops writing logs, rotate the logs and restart the collector. Do not delete the current log file before rotating it.",
#         "expected_output": "Limit is 500 MB. If over, rotate the logs and restart the collector. Do not delete the current log before rotating.",
#         "retrieval_context": ["If a collector stops writing logs, check the log file size. The limit is 500 MB. If the file is over 500 MB, rotate the logs and restart the collector. Do not delete the current log file before rotating it."],
#     },
#     {
#         "id": "Q9",
#         "input": "A build sits in the Jenkins queue for more than 30 minutes. What should you check, and what should you not do?",
#         "actual_output": "Check that at least one build agent is online. Do not create a duplicate build.",
#         "expected_output": "Check that at least one build agent is online. If all are offline, restart one agent. Do not create a duplicate build.",
#         "retrieval_context": ["If a build sits in the Jenkins queue for more than 30 minutes with no agent picking it up, check that at least one build agent is online. If all agents are offline, restart one agent, then the queued build will start. Do not create a duplicate build."],
#     },
#     {
#         "id": "Q10",
#         "input": "BDD tests fail with a version mismatch error. Which version must both test code and stack be on, and what should you fix first?",
#         "actual_output": "The test code and the stack must both be on A-2026.11-build-1042. If the stack is on an older version, upgrade the stack first.",
#         "expected_output": "Both must be on A-2026.11-build-1042. If the stack is older, upgrade the stack first, then rerun. Do not change test code to match the old stack.",
#         "retrieval_context": ["If BDD tests fail with a version mismatch error, check the version file. The test code and the stack must both be on A-2026.11-build-1042. If the stack is on an older version, upgrade the stack first, then rerun the tests. Do not change the test code to match the old stack."],
#     },
# ]

# if __name__ == "__main__":
#     judge = OllamaModel(model="llama3.1:8b")
#     metrics = [
#         FaithfulnessMetric(model=judge, threshold=0.7),
#         AnswerRelevancyMetric(model=judge, threshold=0.7),
#         ContextualPrecisionMetric(model=judge, threshold=0.7),
#         ContextualRecallMetric(model=judge, threshold=0.7),
#     ]
#     test_cases = [
#         LLMTestCase(
#             input=c["input"],
#             actual_output=c["actual_output"],
#             expected_output=c["expected_output"],
#             retrieval_context=c["retrieval_context"],
#         )
#         for c in CASES
#     ]
#     evaluate(test_cases=test_cases, metrics=metrics)
#     print("\nDone. Paste the per-metric scores here — faithfulness,")
#     print("answer relevancy, context precision, context recall —")
#     print("and I will fill those four README rows from the real run.")
# Project B — DeepEval scoring, all 10 questions (2026-11-30, v2 sequential)
# Save as project-b/score_deepeval.py in aiops-llm-eval, then run:
#   py project-b/score_deepeval.py
# v2 fix: the first version ran all 10 cases x 4 metrics in parallel,
# which overloaded local Ollama and hit DeepEval's 88.5s per-attempt
# timeout. This version scores ONE case at a time, ONE metric at a time,
# and raises the per-attempt timeout to 600s. It is slower, but it
# finishes on a laptop. Expect roughly 10-20 minutes for all 10 cases.
# Uses the ACTUAL Ollama answers from the 2026-11-30 generation run
# (9/10 full keyword pass, Q3 missed 'hung'), so it does NOT re-run
# generation — it scores those recorded answers.
# Judge: Ollama llama3.1:8b, local, no API key needed.
# Synthetic data only.

import os

os.environ["DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE"] = "600"

from deepeval.test_case import LLMTestCase
from deepeval.metrics import (
    FaithfulnessMetric,
    AnswerRelevancyMetric,
    ContextualPrecisionMetric,
    ContextualRecallMetric,
)
from deepeval.models import OllamaModel

# One entry per question. "contexts" is the gold runbook chunk that was
# given to the model. "actual_output" is the verbatim Ollama answer from
# the 2026-11-30 run. "expected_output" is the known-correct answer.
CASES = [
    {
        "id": "Q1",
        "input": "A collector fails to register. What is the most likely cause, and the fix?",
        "actual_output": "The most likely cause is an expired registration token. The fix is to re-issue a new token and restart the collector.",
        "expected_output": "Registration token expired (24 hours). Re-issue a new token and restart the collector.",
        "retrieval_context": ["If a collector fails to register, check the registration token first. Tokens are valid for 24 hours. If expired, re-issue a new token and restart the collector. Do not redeploy the stack for a registration failure."],
    },
    {
        "id": "Q2",
        "input": "After a deploy, the stack-status check shows one service DOWN. What should you do first?",
        "actual_output": "Restart only the DOWN service.",
        "expected_output": "Restart only that DOWN service. Do not redeploy the whole stack.",
        "retrieval_context": ["After a deploy, run the stack-status check. Expect all 4 services UP. If one service is DOWN, restart only that service. Do not redeploy the whole stack for a single DOWN service."],
    },
    {
        "id": "Q3",
        "input": "A BDD test run times out. What is the default timeout, and what should you rerun?",
        "actual_output": "The default timeout for a BDD test run is 120 minutes. If the run times out, rerun only the failed suite.",
        "expected_output": "120 minutes. Check for a hung test job, kill the hung job, and rerun only the failed suite, not the full suite.",
        "retrieval_context": ["A BDD test run has a default timeout of 120 minutes. If a run exceeds it, check for a hung test job, kill the hung job, and rerun only the failed suite. Do not rerun the full suite."],
    },
    {
        "id": "Q4",
        "input": "A build fails with DISK_FULL. How much free space is needed, and where should you clear space?",
        "actual_output": "The build host needs at least 10 GB of free space. Clear space in /tmp/build-cache to free up space.",
        "expected_output": "10 GB free needed. Clear /tmp/build-cache, then rerun the build. Do not delete the source checkout.",
        "retrieval_context": ["A build fails with DISK_FULL when the build host has less than 10 GB free. Clear /tmp/build-cache to free space, then rerun the build. Do not delete the source checkout."],
    },
    {
        "id": "Q5",
        "input": "An AMI build fails because the base image is missing. Which base image is needed, and what is the fix?",
        "actual_output": "The base image needed is A-2026.11-build-1042. The fix is to re-pull the base image, then rebuild.",
        "expected_output": "Base image A-2026.11-build-1042. Re-pull it, then rebuild.",
        "retrieval_context": ["An AMI build needs base image A-2026.11-build-1042. If that base image is missing, the build fails. Re-pull the base image, then rebuild. Do not change the build script."],
    },
    {
        "id": "Q6",
        "input": "The BVT finishes but no message arrives in Slack. What should you check first, and what should you rerun?",
        "actual_output": "Check the Slack webhook URL in the pipeline config first. If it's expired or wrong, replace it with the current webhook URL and rerun only the notification step.",
        "expected_output": "Check the Slack webhook URL. If expired or wrong, replace it and rerun only the notification step, not the full BVT.",
        "retrieval_context": ["If the BVT completion message does not arrive in Slack, check the Slack webhook URL in the pipeline config first. If the URL is expired or wrong, replace it with the current webhook URL and rerun only the notification step. Do not rerun the full BVT."],
    },
    {
        "id": "Q7",
        "input": "The test data reset fails before a BDD run. Which backup file should exist, and what if it is missing?",
        "actual_output": "The test data reset fails before a BDD run. The test database backup file \"test-data-backup-2026-11-01.sql\" should exist. If it is missing, restore it from the backup store.",
        "expected_output": "test-data-backup-2026-11-01.sql should exist. If missing, restore it from the backup store, then rerun the reset. Do not run BDD on stale data.",
        "retrieval_context": ["If the test data reset fails before a BDD run, check that the test database backup file test-data-backup-2026-11-01.sql exists. If it is missing, restore it from the backup store, then rerun the reset. Do not run BDD tests on stale test data."],
    },
    {
        "id": "Q8",
        "input": "A collector stops writing logs. What is the log size limit, and what should you do?",
        "actual_output": "The log size limit is 500 MB. If the collector stops writing logs, rotate the logs and restart the collector. Do not delete the current log file before rotating it.",
        "expected_output": "Limit is 500 MB. If over, rotate the logs and restart the collector. Do not delete the current log before rotating.",
        "retrieval_context": ["If a collector stops writing logs, check the log file size. The limit is 500 MB. If the file is over 500 MB, rotate the logs and restart the collector. Do not delete the current log file before rotating it."],
    },
    {
        "id": "Q9",
        "input": "A build sits in the Jenkins queue for more than 30 minutes. What should you check, and what should you not do?",
        "actual_output": "Check that at least one build agent is online. Do not create a duplicate build.",
        "expected_output": "Check that at least one build agent is online. If all are offline, restart one agent. Do not create a duplicate build.",
        "retrieval_context": ["If a build sits in the Jenkins queue for more than 30 minutes with no agent picking it up, check that at least one build agent is online. If all agents are offline, restart one agent, then the queued build will start. Do not create a duplicate build."],
    },
    {
        "id": "Q10",
        "input": "BDD tests fail with a version mismatch error. Which version must both test code and stack be on, and what should you fix first?",
        "actual_output": "The test code and the stack must both be on A-2026.11-build-1042. If the stack is on an older version, upgrade the stack first.",
        "expected_output": "Both must be on A-2026.11-build-1042. If the stack is older, upgrade the stack first, then rerun. Do not change test code to match the old stack.",
        "retrieval_context": ["If BDD tests fail with a version mismatch error, check the version file. The test code and the stack must both be on A-2026.11-build-1042. If the stack is on an older version, upgrade the stack first, then rerun the tests. Do not change the test code to match the old stack."],
    },
]

if __name__ == "__main__":
    judge = OllamaModel(model="llama3.1:8b")
    totals = {"faithfulness": [], "answer_relevancy": [], "contextual_precision": [], "contextual_recall": []}
    for c in CASES:
        print(f"\n{c['id']}: scoring...", flush=True)
        test_case = LLMTestCase(
            input=c["input"],
            actual_output=c["actual_output"],
            expected_output=c["expected_output"],
            retrieval_context=c["retrieval_context"],
        )
        scores = {}
        for name, metric in [
            ("faithfulness", FaithfulnessMetric(model=judge, threshold=0.7)),
            ("answer_relevancy", AnswerRelevancyMetric(model=judge, threshold=0.7)),
            ("contextual_precision", ContextualPrecisionMetric(model=judge, threshold=0.7)),
            ("contextual_recall", ContextualRecallMetric(model=judge, threshold=0.7)),
        ]:
            try:
                metric.measure(test_case)
                scores[name] = metric.score
                totals[name].append(metric.score)
            except Exception as e:
                scores[name] = None
                print(f"  {name}: FAILED — {e}")
            print(f"  {name}: {scores[name]}", flush=True)
        print(f"{c['id']} scores: {scores}", flush=True)
    print("\n=== AVERAGES (10 cases) ===")
    for name, values in totals.items():
        if values:
            print(f"{name}: {sum(values) / len(values):.3f}  (n={len(values)})")
        else:
            print(f"{name}: no scores")
    print("\nDone. Paste the per-case scores and the averages here —")
    print("faithfulness, answer relevancy, context precision, context recall —")
    print("and I will fill those four README rows from the real run.")
