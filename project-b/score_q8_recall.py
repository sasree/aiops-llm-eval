# Project B — Fix: re-score Q8 contextual recall only (2026-11-30)
# Save as project-b/score_q8_recall.py in aiops-llm-eval, then run:
#   py project-b/score_q8_recall.py
# Run AFTER the expansion runs. This is the one metric that timed out
# in the full DeepEval run (Q8 contextual recall, 600s timeout).
# One case, one metric, so it should take a couple of minutes.
# Judge: Ollama llama3.1:8b, local, no API key needed.
# Synthetic data only.

import os

os.environ["DEEPEVAL_PER_ATTEMPT_TIMEOUT_SECONDS_OVERRIDE"] = "600"

from deepeval.test_case import LLMTestCase
from deepeval.metrics import ContextualRecallMetric
from deepeval.models import OllamaModel

if __name__ == "__main__":
    judge = OllamaModel(model="llama3.1:8b")
    test_case = LLMTestCase(
        input="A collector stops writing logs. What is the log size limit, and what should you do?",
        actual_output="The log size limit is 500 MB. If the collector stops writing logs, rotate the logs and restart the collector. Do not delete the current log file before rotating it.",
        expected_output="Limit is 500 MB. If over, rotate the logs and restart the collector. Do not delete the current log before rotating.",
        retrieval_context=["If a collector stops writing logs, check the log file size. The limit is 500 MB. If the file is over 500 MB, rotate the logs and restart the collector. Do not delete the current log file before rotating it."],
    )
    metric = ContextualRecallMetric(model=judge, threshold=0.7)
    try:
        metric.measure(test_case)
        print(f"\nQ8 contextual recall: {metric.score}")
        print("Paste this back, and I will update the recall average to n=10.")
    except Exception as e:
        print(f"\nQ8 contextual recall FAILED again: {e}")
        print("Paste this error back — do not re-run the full 10-case scoring.")
