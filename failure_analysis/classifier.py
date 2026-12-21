import json
import re
from pathlib import Path

from failure_analysis.results import Failure

# Same rules Allure uses for the report, so the CLI and the report never disagree.
CATEGORIES_FILE = Path(__file__).parent.parent / "allure" / "categories.json"
UNCATEGORIZED = "Uncategorized"


def load_categories(path: Path = CATEGORIES_FILE) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


def classify(failure: Failure, categories: list[dict]) -> str:
    """Return the first matching category, the way Allure applies categories.json."""
    for category in categories:
        if failure.status not in category.get("matchedStatuses", [failure.status]):
            continue
        pattern = category.get("messageRegex")
        if pattern is None or re.fullmatch(pattern, failure.message, re.DOTALL):
            return category["name"]
    return UNCATEGORIZED
