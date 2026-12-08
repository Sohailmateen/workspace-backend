from unittest.mock import patch
import pytest

def fetch_weather(city: str) -> dict[str, str | int]:
    # Imagine this calls an external weather API
    raise NotImplementedError

def test_fetch_weather_returns_mocked_data_and_checks_arg() -> None:
    expected = {"city": "Bangalore", "temperature": 28}

    with patch(
        "tests.test_weather_patch_exercise.fetch_weather",
        return_value=expected,
    ) as mock_fetch:
        result = fetch_weather("Bangalore")

        assert result == expected
        mock_fetch.assert_called_once_with("Bangalore")


def test_fetch_weather_raises_exception_and_checks_arg() -> None:
    with patch(
        "tests.test_weather_patch_exercise.fetch_weather",
        side_effect=Exception("API unavailable"),
    ) as mock_fetch:
        with pytest.raises(Exception, match="API unavailable"):
            fetch_weather("Bangalore")

        mock_fetch.assert_called_once_with("Bangalore")