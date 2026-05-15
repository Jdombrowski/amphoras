import pytest

from quality import (
    AllowedValuesCheck,
    CheckSuite,
    MinRowCountCheck,
    NotNullCheck,
    UniqueFieldCheck,
)

RECORDS = [
    {"name": "Chardonnay", "category": "wine", "id": 1},
    {"name": "IPA", "category": "beer", "id": 2},
]


class TestNotNullCheck:
    def test_passes_when_all_fields_present(self):
        result = NotNullCheck(fields=["name", "category"]).run(RECORDS)
        assert result.passed

    def test_fails_when_field_is_null(self):
        records = [{"name": None, "category": "wine"}]
        result = NotNullCheck(fields=["name"]).run(records)
        assert not result.passed
        assert "violations" in result.details

    def test_fails_when_field_is_missing(self):
        records = [{"category": "wine"}]  # "name" key absent
        result = NotNullCheck(fields=["name"]).run(records)
        assert not result.passed


class TestMinRowCountCheck:
    def test_passes_when_count_met(self):
        result = MinRowCountCheck(min_count=2).run(RECORDS)
        assert result.passed

    def test_fails_when_count_not_met(self):
        result = MinRowCountCheck(min_count=10).run(RECORDS)
        assert not result.passed

    def test_passes_on_exact_count(self):
        result = MinRowCountCheck(min_count=len(RECORDS)).run(RECORDS)
        assert result.passed

    def test_fails_on_empty(self):
        result = MinRowCountCheck(min_count=1).run([])
        assert not result.passed


class TestAllowedValuesCheck:
    def test_passes_when_all_values_allowed(self):
        result = AllowedValuesCheck(field="category", allowed={"wine", "beer"}).run(RECORDS)
        assert result.passed

    def test_fails_when_value_not_in_set(self):
        records = [{"category": "spirits"}]
        result = AllowedValuesCheck(field="category", allowed={"wine", "beer"}).run(records)
        assert not result.passed
        assert "violations" in result.details


class TestUniqueFieldCheck:
    def test_passes_when_all_unique(self):
        result = UniqueFieldCheck(field="id").run(RECORDS)
        assert result.passed

    def test_fails_when_duplicates_found(self):
        records = [{"id": 1}, {"id": 1}]
        result = UniqueFieldCheck(field="id").run(records)
        assert not result.passed
        assert 1 in result.details["duplicates"]


class TestCheckResult:
    def test_bool_true_when_passed(self):
        result = NotNullCheck(fields=["name"]).run(RECORDS)
        assert bool(result) is True

    def test_bool_false_when_failed(self):
        result = MinRowCountCheck(min_count=999).run(RECORDS)
        assert bool(result) is False

    def test_repr_contains_status(self):
        result = MinRowCountCheck(min_count=1).run(RECORDS)
        assert "PASS" in repr(result)


class TestCheckSuite:
    def test_all_pass_does_not_raise(self):
        suite = CheckSuite("test", checks=[
            MinRowCountCheck(min_count=1),
            NotNullCheck(fields=["name"]),
        ])
        suite.assert_all_pass(RECORDS)  # should not raise

    def test_raises_on_failure_with_suite_name(self):
        suite = CheckSuite("beverages", checks=[MinRowCountCheck(min_count=100)])
        with pytest.raises(ValueError, match="beverages"):
            suite.assert_all_pass(RECORDS)

    def test_run_returns_all_results(self):
        suite = CheckSuite("test", checks=[
            MinRowCountCheck(min_count=1),
            UniqueFieldCheck(field="id"),
        ])
        results = suite.run(RECORDS)
        assert len(results) == 2
