import pytest

from pyctgov.client import ClinicalTrialsClient
from pyctgov.enums import ResponseFormat, StudyStatus

import requests

def test_get_version_info(client, mocker):
    resp = mocker.MagicMock()
    resp.json.return_value = {"version": "2.0"}
    client.session.get.return_value = resp

    assert client.get_version_info() == {"version": "2.0"}

    called_url = client.session.get.call_args_list[0][0][0]
    assert called_url.endswith("/version")

def test_get_raises_runtime_error_on_request_exception(client, mocker):
    client.session.get.side_effect = requests.exceptions.ConnectionError("Error")
    with pytest.raises(RuntimeError, match="API request failed"):
        client._get(endpoint="version")

def test_client_initialization_sets_session_and_headers(mocker, mock_session):

    patched = mocker.patch("requests_cache.CachedSession", return_value=mock_session)
    client = ClinicalTrialsClient(timeout=30, cache_name="foo_cache", cache_expire_after=3600)
    patched.assert_called_once_with(cache_name="foo_cache", backend="sqlite", expire_after=3600)

    mock_session.headers.update.assert_called_once_with({"Accept": "application/json", "User-Agent": "pyctgov-client/1.0"})
    assert client.timeout == 30

def test_get_studies_params_and_pagination(client, mocker):
    """Ensure query and status parameters are set, underscores converted, and paging works."""

    # Test with JSON format
    resp1 = mocker.MagicMock()
    resp1.headers = {}
    resp1.json.return_value = {"studies": [{"id": 1}], "nextPageToken": "next"}

    resp2 = mocker.MagicMock()
    resp2.headers = {}
    resp2.json.return_value = {"studies": [{"id": 2}], "nextPageToken": None}

    client.session.get.side_effect = [resp1, resp2]

    pages = list(
        client.get_studies(
            query="diabetes",
            status=StudyStatus.RECRUITING,
            page_size=50,
            format=ResponseFormat.JSON,
            filter_ids="NCT1,NCT2",
        )
    )

    assert client.session.get.call_count == 2

    first_params = client.session.get.call_args_list[0].kwargs["params"]
    assert first_params["query.term"] == "diabetes"
    assert first_params["filter.overallStatus"] == StudyStatus.RECRUITING
    assert first_params["pageSize"] == 50
    assert first_params["format"] == ResponseFormat.JSON
    assert first_params["filter.ids"] == "NCT1,NCT2"

    seconds_params = client.session.get.call_args_list[1].kwargs["params"]
    assert seconds_params["pageToken"] == "next"

    assert pages == [resp1.json(), resp2.json()]

    client.session.get.reset_mock()

    # Test with CSV format
    resp1 = mocker.MagicMock()
    resp1.headers = {"x-next-page-token": "p2"}
    resp1.text = "page1"

    resp2 = mocker.MagicMock()
    resp2.headers = {}
    resp2.text = "page2"

    client.session.get.side_effect = [resp1, resp2]

    pages = list(client.get_studies(format=ResponseFormat.CSV, page_size=1))
    assert client.session.get.call_count == 2
    assert pages == ["page1", "page2"]
