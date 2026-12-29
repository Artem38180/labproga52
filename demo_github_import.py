"""Демонстрация удаленного импорта пакета напрямую с GitHub Raw.

Запуск (ПОСЛЕ того как репозиторий lr1-openweather-package залит на GitHub):
    python demo_github_import.py
"""

import os

from remote_import import register_github_package

GITHUB_RAW_SRC = "https://raw.githubusercontent.com/Artem38180/openweather-api-artem38180/main/src"
PACKAGE_NAME = "openweather_artem38180"
SUBMODULES = ["__version__", "exceptions", "models", "utils", "client"]


def main() -> None:
    register_github_package(
        raw_base_url=GITHUB_RAW_SRC,
        package_name=PACKAGE_NAME,
        submodules=SUBMODULES,
    )

    import openweather_artem38180 as ow  # type: ignore[import-not-found]

    print(f"Пакет {ow.__name__} v{ow.__version__} загружен с GitHub!")
    print(f"Источник: {ow.__spec__.origin}")

    api_key = os.getenv("OPENWEATHER_API_KEY")
    if api_key:
        client = ow.OpenWeatherClient(api_key=api_key, units="metric", lang="ru")
        weather = client.get_current_weather("Moscow")
        print(ow.format_weather_summary(weather))
    else:
        print(
            "Переменная OPENWEATHER_API_KEY не задана — проверка конвертации: "
            f"300 K = {ow.kelvin_to_celsius(300.0)} °C"
        )


if __name__ == "__main__":
    main()
