from unittest.mock import Mock, patch

import pytest
import requests

from src.api_client import fetch_json


@patch("src.api_client.requests.get")
def test_api_available(mock_get):
    response = Mock()
    response.status_code = 200
    response.json.return_value = {"version": "6.2043"}
    response.raise_for_status.return_value = None

    mock_get.return_value = response

    result = fetch_json("https://example.com/api")

    assert result == {"version": "6.2043"}
    mock_get.assert_called_once()


@patch("src.api_client.requests.get")
def test_api_timeout(mock_get):
    mock_get.side_effect = requests.Timeout("Connection timed out")

    with pytest.raises(requests.Timeout):
        fetch_json("https://example.com/api", timeout=1)


@patch("src.api_client.requests.get")
def test_api_500_retry(mock_get):
    response_500 = Mock()
    response_500.status_code = 500

    response_200 = Mock()
    response_200.status_code = 200
    response_200.json.return_value = {"status": "ok"}
    response_200.raise_for_status.return_value = None

    mock_get.side_effect = [response_500, response_200]

    result = fetch_json("https://example.com/api", retries=1)

    assert result == {"status": "ok"}
    assert mock_get.call_count == 2