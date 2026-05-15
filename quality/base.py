from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class CheckResult:
    passed: bool
    check_name: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)

    def __bool__(self) -> bool:
        return self.passed

    def __repr__(self) -> str:
        status = "PASS" if self.passed else "FAIL"
        return f"[{status}] {self.check_name}: {self.message}"


class BaseCheck(ABC):
    """Stable contract for all quality checks regardless of backend.

    Implementations can be pure Python, Great Expectations, Soda, etc.
    A DAG only ever sees this interface.
    """

    name: str

    @abstractmethod
    def run(self, records: list[dict[str, Any]]) -> CheckResult:
        ...


class CheckSuite:
    """Runs a collection of checks and aggregates results.

    Designed to be backend-agnostic — swap pure Python checks for GE-backed
    ones without changing how a DAG calls the suite.
    """

    def __init__(self, name: str, checks: list[BaseCheck]):
        self.name = name
        self.checks = checks

    def run(self, records: list[dict[str, Any]]) -> list[CheckResult]:
        return [check.run(records) for check in self.checks]

    def assert_all_pass(self, records: list[dict[str, Any]]) -> None:
        results = self.run(records)
        failures = [r for r in results if not r]
        if failures:
            summary = "\n".join(f"  {r}" for r in failures)
            raise ValueError(f"Suite '{self.name}' had {len(failures)} failure(s):\n{summary}")
