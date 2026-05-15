from typing import Any

from .base import BaseCheck, CheckResult


class NotNullCheck(BaseCheck):
    """Fails if any record has a null value for the specified fields."""

    name = "not_null"

    def __init__(self, fields: list[str]):
        self.fields = fields

    def run(self, records: list[dict[str, Any]]) -> CheckResult:
        violations = {
            i: [f for f in self.fields if records[i].get(f) is None]
            for i in range(len(records))
            if any(records[i].get(f) is None for f in self.fields)
        }
        if violations:
            return CheckResult(
                passed=False,
                check_name=self.name,
                message=f"Null values found in fields {self.fields}",
                details={"violations": violations},
            )
        return CheckResult(passed=True, check_name=self.name, message="All required fields are non-null")


class MinRowCountCheck(BaseCheck):
    """Fails if fewer than `min_count` records are present."""

    name = "min_row_count"

    def __init__(self, min_count: int):
        self.min_count = min_count

    def run(self, records: list[dict[str, Any]]) -> CheckResult:
        count = len(records)
        if count < self.min_count:
            return CheckResult(
                passed=False,
                check_name=self.name,
                message=f"Expected at least {self.min_count} rows, got {count}",
            )
        return CheckResult(
            passed=True,
            check_name=self.name,
            message=f"Row count {count} meets minimum {self.min_count}",
        )


class AllowedValuesCheck(BaseCheck):
    """Fails if any record has a value outside the allowed set for a field."""

    name = "allowed_values"

    def __init__(self, field: str, allowed: set[Any]):
        self.field = field
        self.allowed = allowed

    def run(self, records: list[dict[str, Any]]) -> CheckResult:
        violations = [r for r in records if r.get(self.field) not in self.allowed]
        if violations:
            return CheckResult(
                passed=False,
                check_name=self.name,
                message=f"Field '{self.field}' has values outside allowed set {self.allowed}",
                details={"violations": violations},
            )
        return CheckResult(
            passed=True,
            check_name=self.name,
            message=f"All '{self.field}' values are within allowed set",
        )


class UniqueFieldCheck(BaseCheck):
    """Fails if a field contains duplicate values across records."""

    name = "unique_field"

    def __init__(self, field: str):
        self.field = field

    def run(self, records: list[dict[str, Any]]) -> CheckResult:
        values = [r.get(self.field) for r in records]
        seen, duplicates = set(), set()
        for v in values:
            (duplicates if v in seen else seen).add(v)
        if duplicates:
            return CheckResult(
                passed=False,
                check_name=self.name,
                message=f"Field '{self.field}' has duplicate values: {duplicates}",
                details={"duplicates": list(duplicates)},
            )
        return CheckResult(
            passed=True,
            check_name=self.name,
            message=f"All '{self.field}' values are unique",
        )
