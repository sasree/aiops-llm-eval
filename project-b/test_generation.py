# Project B — Generation check, Q1 only (2026-11-26)
# Save as project-b/test_generation.py in aiops-llm-eval, then run:
#   py project-b/test_generation.py
# Needs Ollama running locally with llama3.1:8b, as in Project A.
# If Ollama is not running, start it first, then check with: ollama list
# No API key needed. This is the generation step before DeepEval / Ragas scoring.
# Synthetic data only.

import json
import urllib.request

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "llama3.1:8b"

# Q1, with its expected chunk B-RB-01
QUESTION = "A collector fails to register. What is the most likely cause, and the fix?"
CONTEXT = "If a collector fails to register, check the registration token first. Tokens are valid for 24 hours. If expired, re-issue a new token and restart the collector. Do not redeploy the stack for a registration failure."
EXPECTED_KEYWORDS = ["token", "expired", "re-issue", "restart"]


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
    print("Question:", QUESTION)
    print("Context:", CONTEXT)
    print()
    try:
        answer = ask_ollama(QUESTION, CONTEXT)
    except Exception as e:
        print("Ollama call failed:", e)
        print("Check Ollama is running, and run: ollama list")
        print("It should show llama3.1:8b.")
        raise SystemExit(1)
    print("Answer from Ollama:")
    print(answer)
    print()
    found = [k for k in EXPECTED_KEYWORDS if k.lower() in answer.lower()]
    print(f"Expected keywords found: {len(found)}/{len(EXPECTED_KEYWORDS)} — {found}")
    missing = [k for k in EXPECTED_KEYWORDS if k.lower() not in answer.lower()]
    if missing:
        print(f"Missing keywords: {missing}")
    else:
        print("All expected keywords present — answer stays close to the context.")
