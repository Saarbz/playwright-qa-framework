"""MCP server that lets an AI agent ask about recent test failures.

Run with: python -m failure_analysis.mcp_server
Reads results from FAILURE_RESULTS_DIR (default: allure-results).
"""

import os
from pathlib import Path

from mcp.server.mcpserver import MCPServer

from failure_analysis.classifier import classify, load_categories
from failure_analysis.llm import llm_available, summarize
from failure_analysis.results import load_failures

server = MCPServer("failure-analysis")


def _results_dir() -> Path:
    return Path(os.getenv("FAILURE_RESULTS_DIR", "allure-results"))


@server.tool()
def list_recent_failures(limit: int = 10) -> list[dict]:
    """List the most recent failed or broken tests with their rule-based category."""
    categories = load_categories()
    return [
        {
            "test": failure.full_name,
            "status": failure.status,
            "category": classify(failure, categories),
            "message": failure.first_line,
        }
        for failure in load_failures(_results_dir())[:limit]
    ]


@server.tool()
def explain_failure(test: str) -> str:
    """Explain one failure: category, full error and stack trace, plus an LLM summary
    when ANTHROPIC_API_KEY is set. `test` is a full test name or a unique part of it."""
    matches = [f for f in load_failures(_results_dir()) if test in f.full_name]
    if not matches:
        return f"No failed test matching '{test}'."
    if len(matches) > 1:
        names = "\n".join(f.full_name for f in matches)
        return f"'{test}' matches several failures, be more specific:\n{names}"

    failure = matches[0]
    category = classify(failure, load_categories())
    parts = [
        f"Test: {failure.full_name}",
        f"Category: {category}",
        f"Error:\n{failure.message}",
        f"Trace:\n{failure.trace}",
    ]
    if llm_available():
        parts.append(f"Summary:\n{summarize(failure, category)}")
    return "\n\n".join(parts)


if __name__ == "__main__":
    server.run()
