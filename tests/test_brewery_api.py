from unittest.mock import MagicMock, call, patch

import pytest

from extractors.brewery_api import MAX_PER_PAGE, BreweryApiExtractor

SAMPLE_BREWERY = {
    "id": "abc123",
    "name": "Test Brewery",
    "brewery_type": "micro",
    "city": "Denver",
    "state_province": "Colorado",
    "country": "United States",
}


def make_response(data: list) -> MagicMock:
    mock = MagicMock()
    mock.json.return_value = data
    return mock


class TestBreweryApiExtractorInit:
    def test_source_label(self):
        assert BreweryApiExtractor().source == "open_brewery_db"

    def test_per_page_capped_at_max(self):
        assert BreweryApiExtractor(per_page=9999).per_page == MAX_PER_PAGE

    def test_filters_excludes_none_values(self):
        extractor = BreweryApiExtractor(by_state="colorado", by_type=None)
        assert "by_state" in extractor.filters
        assert "by_type" not in extractor.filters

    def test_empty_filters_when_no_args(self):
        assert BreweryApiExtractor().filters == {}


class TestBreweryApiExtractorExtract:
    @patch("extractors.brewery_api.requests.get")
    def test_returns_records(self, mock_get):
        mock_get.return_value = make_response([SAMPLE_BREWERY])
        records = BreweryApiExtractor().extract()
        assert len(records) == 1
        assert records[0]["name"] == "Test Brewery"

    @patch("extractors.brewery_api.requests.get")
    def test_paginates_until_short_page(self, mock_get):
        full_page = [SAMPLE_BREWERY] * MAX_PER_PAGE
        short_page = [SAMPLE_BREWERY] * 5
        mock_get.side_effect = [make_response(full_page), make_response(short_page)]

        records = BreweryApiExtractor().extract()

        assert len(records) == MAX_PER_PAGE + 5
        assert mock_get.call_count == 2

    @patch("extractors.brewery_api.requests.get")
    def test_stops_on_empty_page(self, mock_get):
        mock_get.side_effect = [
            make_response([SAMPLE_BREWERY] * MAX_PER_PAGE),
            make_response([]),
        ]
        records = BreweryApiExtractor().extract()
        assert len(records) == MAX_PER_PAGE
        assert mock_get.call_count == 2

    @patch("extractors.brewery_api.requests.get")
    def test_filters_passed_to_api(self, mock_get):
        mock_get.return_value = make_response([])
        BreweryApiExtractor(by_state="colorado", by_type="micro").extract()

        _, kwargs = mock_get.call_args
        assert kwargs["params"]["by_state"] == "colorado"
        assert kwargs["params"]["by_type"] == "micro"

    @patch("extractors.brewery_api.requests.get")
    def test_raises_on_http_error(self, mock_get):
        mock_get.return_value = MagicMock()
        mock_get.return_value.raise_for_status.side_effect = Exception("404")

        with pytest.raises(Exception, match="404"):
            BreweryApiExtractor().extract()

    @patch("extractors.brewery_api.requests.get")
    def test_page_increments_across_calls(self, mock_get):
        full_page = [SAMPLE_BREWERY] * MAX_PER_PAGE
        mock_get.side_effect = [make_response(full_page), make_response([])]

        BreweryApiExtractor().extract()

        first_call_params = mock_get.call_args_list[0][1]["params"]
        second_call_params = mock_get.call_args_list[1][1]["params"]
        assert first_call_params["page"] == 1
        assert second_call_params["page"] == 2
