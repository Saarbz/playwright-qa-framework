"""Optional LLM summary of a failure. Everything else in the package works without it."""

import os

from failure_analysis.results import Failure

MODEL = os.getenv("ANALYSIS_MODEL", "claude-opus-5-5")

SYSTEM_PROMPT = (
    "You are a senior test automation engineer triaging a failed automated test. "
    "Given the test name, a rule-based category, the error message and the stack trace, "
    "reply in 3-5 plain sentences: the most likely cause, whether it looks like a product "
    "bug, a test code problem or an environment issue, and the first thing to check. "
    "Base the answer only on the evidence given and say so when it is not enough."
)


def llm_available() -> bool:
    return bool(os.getenv("ANTHROPIC_API_KEY"))


def summarize(failure: Failure, category: str) -> str:
    # Imported here so the framework runs without the optional [ai] dependencies.
    import anthropic

    client = anthropic.Anthropic()
    details = (
        f"Test: {failure.full_name}\n"
        f"Status: {failure.status}\n"
        f"Category: {category}\n\n"
        f"Error message:\n{failure.message}\n\n"
        f"Stack trace:\n{failure.trace}"
    )
    try:
        response = client.beta.messages.create(
            model=MODEL,
            max_tokens=4000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": "low"},
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": details}],
        )
    except anthropic.AuthenticationError:
        return "LLM summary skipped: the API key was rejected."
    except anthropic.APIConnectionError:
        return "LLM summary skipped: could not reach the API."
    except anthropic.APIStatusError as error:
        return f"LLM summary skipped: API error {error.status_code}."

    if response.stop_reason == "refusal":
        return "LLM summary unavailable: the model declined this request."
    return "".join(block.text for block in response.content if block.type == "text").strip()
