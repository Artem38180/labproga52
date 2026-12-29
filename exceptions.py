"""Custom exceptions for the OpenWeather API client."""

from typing import Optional


class WeatherError(Exception):
    """Base exception for all errors raised by openweather_artem38180."""


class APIKeyError(WeatherError):
    """Raised when the API key is missing, empty, or rejected (HTTP 401)."""


class CityNotFoundError(WeatherError):
    """Raised when the requested city or location cannot be found (HTTP 404)."""


class RateLimitError(WeatherError):
    """Raised when the OpenWeather API rate limit is exceeded (HTTP 429)."""


class APIResponseError(WeatherError):
    """Raised on unexpected HTTP or network errors from the OpenWeather API."""

    def __init__(self, message: str, status_code: Optional[int] = None) -> None:
        super().__init__(message)
        self.status_code = status_code
