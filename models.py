"""Typed data models for OpenWeather API responses."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class WeatherData:
    """Normalized representation of current weather data."""

    city: str
    country: str
    temperature: float
    feels_like: float
    humidity: int
    pressure: int
    wind_speed: float
    description: str
    condition_main: str
    units: str = "metric"
    raw: Optional[Dict[str, Any]] = None

    @classmethod
    def from_api_response(
        cls,
        payload: Dict[str, Any],
        units: str = "metric",
    ) -> "WeatherData":
        """Build a WeatherData instance from a raw OpenWeather JSON response."""
        main_section: Dict[str, Any] = payload.get("main", {})
        weather_list: List[Dict[str, Any]] = payload.get("weather", [])
        weather_info: Dict[str, Any] = weather_list[0] if weather_list else {}
        wind_section: Dict[str, Any] = payload.get("wind", {})
        sys_section: Dict[str, Any] = payload.get("sys", {})

        return cls(
            city=str(payload.get("name", "")),
            country=str(sys_section.get("country", "")),
            temperature=float(main_section.get("temp", 0.0)),
            feels_like=float(main_section.get("feels_like", 0.0)),
            humidity=int(main_section.get("humidity", 0)),
            pressure=int(main_section.get("pressure", 0)),
            wind_speed=float(wind_section.get("speed", 0.0)),
            description=str(weather_info.get("description", "")),
            condition_main=str(weather_info.get("main", "")),
            units=units,
            raw=payload,
        )


@dataclass(frozen=True)
class ForecastItem:
    """Single forecast interval returned by the 5-day / 3-hour forecast API."""

    timestamp_txt: str
    temperature: float
    feels_like: float
    humidity: int
    description: str
    wind_speed: float

    @classmethod
    def from_api_item(cls, item: Dict[str, Any]) -> "ForecastItem":
        """Build a ForecastItem from one element of the forecast list."""
        main_section: Dict[str, Any] = item.get("main", {})
        weather_list: List[Dict[str, Any]] = item.get("weather", [])
        weather_info: Dict[str, Any] = weather_list[0] if weather_list else {}
        wind_section: Dict[str, Any] = item.get("wind", {})

        return cls(
            timestamp_txt=str(item.get("dt_txt", "")),
            temperature=float(main_section.get("temp", 0.0)),
            feels_like=float(main_section.get("feels_like", 0.0)),
            humidity=int(main_section.get("humidity", 0)),
            description=str(weather_info.get("description", "")),
            wind_speed=float(wind_section.get("speed", 0.0)),
        )


@dataclass(frozen=True)
class ForecastData:
    """Normalized representation of a multi-interval weather forecast."""

    city: str
    country: str
    items: List[ForecastItem]
    units: str = "metric"

    @classmethod
    def from_api_response(
        cls,
        payload: Dict[str, Any],
        units: str = "metric",
    ) -> "ForecastData":
        """Build a ForecastData instance from a raw forecast JSON response."""
        city_section: Dict[str, Any] = payload.get("city", {})
        raw_items: List[Dict[str, Any]] = payload.get("list", [])
        items = [ForecastItem.from_api_item(entry) for entry in raw_items]

        return cls(
            city=str(city_section.get("name", "")),
            country=str(city_section.get("country", "")),
            items=items,
            units=units,
        )
