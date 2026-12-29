"""Utility helpers for temperature conversion and human-readable formatting."""

from typing import Dict

from .models import WeatherData

UNIT_SYMBOLS: Dict[str, str] = {
    "metric": "°C",
    "imperial": "°F",
    "standard": "K",
}

WIND_UNITS: Dict[str, str] = {
    "metric": "м/с",
    "imperial": "миль/ч",
    "standard": "м/с",
}


def kelvin_to_celsius(temp_k: float) -> float:
    """Convert temperature from Kelvin to Celsius."""
    return round(temp_k - 273.15, 2)


def celsius_to_fahrenheit(temp_c: float) -> float:
    """Convert temperature from Celsius to Fahrenheit."""
    return round((temp_c * 9.0 / 5.0) + 32.0, 2)


def fahrenheit_to_celsius(temp_f: float) -> float:
    """Convert temperature from Fahrenheit to Celsius."""
    return round((temp_f - 32.0) * 5.0 / 9.0, 2)


def format_weather_summary(weather: WeatherData) -> str:
    """Format a WeatherData object into a readable single-line Russian summary."""
    temp_unit = UNIT_SYMBOLS.get(weather.units, "°C")
    wind_unit = WIND_UNITS.get(weather.units, "м/с")
    location = f"{weather.city}, {weather.country}" if weather.country else weather.city
    return (
        f"{location}: {weather.temperature}{temp_unit} "
        f"(ощущается как {weather.feels_like}{temp_unit}), "
        f"{weather.description}, влажность {weather.humidity}%, "
        f"ветер {weather.wind_speed} {wind_unit}"
    )
