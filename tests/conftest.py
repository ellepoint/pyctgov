import pytest
import requests_cache

from pyctgov.client import ClinicalTrialsClient


@pytest.fixture
def mock_session(mocker):
    """Mocks the requests_cache.CachedSession object."""
    mock_sess = mocker.MagicMock(spec=requests_cache.CachedSession)
    mock_sess.raise_for_status = mocker.MagicMock()

    mock_sess.headers = mocker.MagicMock(spec=dict)
    mock_sess.headers.update = mocker.MagicMock()

    mock_sess.get = mocker.MagicMock()
    return mock_sess


@pytest.fixture
def client(mocker, mock_session):
    """
    Returns a ClinicalTrialsClient instance where the
    internal session is completely mocked for unit testing.
    """
    mocker.patch("requests_cache.CachedSession", return_value=mock_session)
    client = ClinicalTrialsClient()
    client.session = mock_session
    return client
