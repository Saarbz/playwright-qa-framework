"""Print a triage report of the latest failures.

Usage: python -m failure_analysis.report [--results allure-results] [--llm] [--limit N]
"""

import argparse
from pathlib import Path

from failure_analysis.classifier import classify, load_categories
from failure_analysis.llm import llm_available, summarize
from failure_analysis.results import Failure, load_failures

LLM_SKIPPED_NOTICE = "LLM summaries skipped: ANTHROPIC_API_KEY is not set."


def describe(failure: Failure, categories: list[dict], use_llm: bool) -> str:
    category = classify(failure, categories)
    lines = [f"[{category}] {failure.full_name}", f"  {failure.first_line}"]
    if use_llm:
        lines.append(f"  Summary: {summarize(failure, category)}")
    return "\n".join(lines)


def build_report(results_dir: Path, use_llm: bool, limit: int) -> str:
    failures = load_failures(results_dir)[:limit]
    if not failures:
        return f"No failed tests in {results_dir}."

    categories = load_categories()
    use_llm = use_llm and llm_available()
    sections = [f"{len(failures)} failed test(s) in {results_dir}"]
    sections += [describe(failure, categories, use_llm) for failure in failures]
    return "\n\n".join(sections)


def main() -> None:
    parser = argparse.ArgumentParser(description="Triage failed tests from Allure results.")
    parser.add_argument("--results", type=Path, default=Path("allure-results"))
    parser.add_argument("--llm", action="store_true", help="add an LLM summary per failure")
    parser.add_argument("--limit", type=int, default=20)
    args = parser.parse_args()

    if args.llm and not llm_available():
        print(LLM_SKIPPED_NOTICE + "\n")
    print(build_report(args.results, args.llm, args.limit))


if __name__ == "__main__":
    main()
