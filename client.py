"""Zero-dependency HTTP client for the OpenWeatherMap API."""

import json
from typing import Any, Callable, Dict, NoReturn, Optional
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from .exceptions import (
    APIKeyError,
    APIResponseError,
    CityNotFoundError,
    RateLimitError,
)
from .models import ForecastData, WeatherData

DEFAULT_BASE_URL = "https://api.openweathermap.org/data/2.5"
ALLOWED_UNITS = ("metric", "imperial", "standard")


class OpenWeatherClient:
    """Client for fetching current weather and forecasts from OpenWeatherMap.

    Uses only the Python standard library (urllib), so it works with zero
    external runtime dependencies and supports remote import out of the box.
    """

    def __init__(
        self,
        api_key: str,
        *,
        units: str = "metric",
        lang: str = "ru",
        timeout: float = 10.0,
        base_url: str = DEFAULT_BASE_URL,
        http_get: Optional[Callable[[str, float], Dict[str, Any]]] = None,
    ) -> None:
        cleaned_key = api_key.strip() if isinstance(api_key, str) else ""
        if not cleaned_key:
            raise APIKeyError("OpenWeather API key must be a non-empty string.")
        if units not in ALLOWED_UNITS:
            raise ValueError(
                f"Invalid units {units!r}. Expected one of: {', '.join(ALLOWED_UNITS)}."
            )
        if timeout <= 0:
            raise ValueError("timeout must be greater than zero.")

        self.api_key = cleaned_key
        self.units = units
        self.lang = lang
        self.timeout = timeout
        self.base_url = base_url.rstrip("/")
        self._http_get = http_get if http_get is not None else self._default_http_get

    def _build_url(self, endpoint: str, params: Dict[str, Any]) -> str:
        query_params = dict(params)
        query_params["appid"] = self.api_key
        query_params.setdefault("units", self.units)
        query_params.setdefault("lang", self.lang)
        return f"{self.base_url}/{endpoint.lstrip('/')}?{urlencode(query_params)}"

    def _default_http_get(self, url: str, timeout: float) -> Dict[str, Any]:
        request = Request(url, headers={"Accept": "application/json"})
        try:
            with urlopen(request, timeout=timeout) as response:
                raw_body = response.read().decode("utf-8")
        except HTTPError as exc:
            self._raise_for_http_error(exc)
        except URLError as exc:
            raise APIResponseError(f"Network error: {exc.reason}") from exc

        try:
            data = json.loads(raw_body)
        except json.JSONDecodeError as exc:
            raise APIResponseError("Failed to decode JSON response from API.") from exc

        if not isinstance(data, dict):
            raise APIResponseError("Unexpected JSON payload format: expected object.")
        return data

    def _raise_for_http_error(self, exc: HTTPError) -> NoReturn:
        status = exc.code
        detail = ""
        try:
            body = exc.read().decode("utf-8")
            parsed = json.loads(body)
            if isinstance(parsed, dict) and "message" in parsed:
                detail = str(parsed["message"])
        except (OSError, ValueError, UnicodeDecodeError):
            detail = exc.reason if isinstance(exc.reason, str) else ""

        message = f"OpenWeather API error ({status})" + (f": {detail}" if detail else "")
        if status == 401:
            raise APIKeyError(message) from exc
        if status == 404:
            raise CityNotFoundError(message) from exc
        if status == 429:
            raise RateLimitError(message) from exc
        raise APIResponseError(message, status_code=status) from exc

    def _request_json(self, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        url = self._build_url(endpoint, params)
        return self._http_get(url, self.timeout)

    def get_current_weather(self, city: str) -> WeatherData:
        """Fetch current weather data for the specified city name."""
        cleaned_city = city.strip() if isinstance(city, str) else ""
        if not cleaned_city:
            raise ValueError("city must be a non-empty string.")
        payload = self._request_json("weather", {"q": cleaned_city})
        return WeatherData.from_api_response(payload, units=self.units)

    def get_weather_by_coords(self, lat: float, lon: float) -> WeatherData:
        """Fetch current weather data by geographic coordinates."""
        if not (-90.0 <= lat <= 90.0):
            raise ValueError("lat must be between -90 and 90.")
        if not (-180.0 <= lon <= 180.0):
            raise ValueError("lon must be between -180 and 180.")
        payload = self._request_json("weather", {"lat": lat, "lon": lon})
        return WeatherData.from_api_response(payload, units=self.units)

    def get_forecast(self, city: str, count: Optional[int] = None) -> ForecastData:
        """Fetch 5-day / 3-hour weather forecast for the specified city."""
        cleaned_city = city.strip() if isinstance(city, str) else ""
        if not cleaned_city:
            raise ValueError("city must be a non-empty string.")
        params: Dict[str, Any] = {"q": cleaned_city}
        if count is not None:
            if count <= 0:
                raise ValueError("count must be a positive integer.")
            params["cnt"] = count
        payload = self._request_json("forecast", params)
        return ForecastData.from_api_response(payload, units=self.units)
