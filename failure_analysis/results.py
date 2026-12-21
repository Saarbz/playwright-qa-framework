import json
from dataclasses import dataclass
from pathlib import Path

FAILED_STATUSES = {"failed", "broken"}


@dataclass(frozen=True)
class Failure:
    name: str
    full_name: str
    status: str
    message: str
    trace: str
    stop: int

    @property
    def first_line(self) -> str:
        lines = self.message.strip().splitlines()
        return lines[0] if lines else ""


def load_failures(results_dir: Path) -> list[Failure]:
    """Read failed and broken tests from Allure result files, newest first.

    A rerun test leaves one result file per attempt, so only the latest
    attempt of each test is kept.
    """
    latest: dict[str, dict] = {}
    for path in results_dir.glob("*-result.json"):
        result = json.loads(path.read_text(encoding="utf-8"))
        key = result.get("fullName") or result["name"]
        if key not in latest or result.get("stop", 0) > latest[key].get("stop", 0):
            latest[key] = result

    failures = [
        Failure(
            name=result["name"],
            full_name=result.get("fullName", result["name"]),
            status=result["status"],
            message=result.get("statusDetails", {}).get("message", ""),
            trace=result.get("statusDetails", {}).get("trace", ""),
            stop=result.get("stop", 0),
        )
        for result in latest.values()
        if result["status"] in FAILED_STATUSES
    ]
    return sorted(failures, key=lambda failure: failure.stop, reverse=True)
