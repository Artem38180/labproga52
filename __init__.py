"""OpenWeatherMap API client package by Artem38180."""

from .__version__ import __version__
from .client import DEFAULT_BASE_URL, OpenWeatherClient
from .exceptions import (
    APIKeyError,
    APIResponseError,
    CityNotFoundError,
    RateLimitError,
    WeatherError,
)
from .models import ForecastData, ForecastItem, WeatherData
from .utils import (
    celsius_to_fahrenheit,
    fahrenheit_to_celsius,
    format_weather_summary,
    kelvin_to_celsius,
)

__all__ = [
    "__version__",
    "DEFAULT_BASE_URL",
    "OpenWeatherClient",
    "WeatherData",
    "ForecastItem",
    "ForecastData",
    "WeatherError",
    "APIKeyError",
    "CityNotFoundError",
    "RateLimitError",
    "APIResponseError",
    "kelvin_to_celsius",
    "celsius_to_fahrenheit",
    "fahrenheit_to_celsius",
    "format_weather_summary",
]
