"""Демонстрация удаленного импорта через локальный HTTP-сервер.

Запуск (работает полностью автономно, без интернета и установок):
    python demo_remote_import.py

Скрипт:
1. Поднимает временный HTTP-сервер (аналог `python -m http.server`)
   на папке `root_for_http/`.
2. Регистрирует `url_hook` в `sys.path_hooks` и добавляет URL в `sys.path`.
3. Удаленно импортирует простой модуль `myremotemodule`.
4. Удаленно импортирует наш пакет `openweather_artem38180` из ЛР-1
   (вместе со всеми подмодулями и относительными импортами).
5. Проверяет работу `OpenWeatherClient` и `format_weather_summary`.
"""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
from typing import Any, Dict

from remote_import import add_remote_url


class QuietHTTPRequestHandler(SimpleHTTPRequestHandler):
    """HTTP-обработчик без лишнего шума в консоли."""

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


def main() -> None:
    root_dir = Path(__file__).resolve().parent / "root_for_http"
    handler = partial(QuietHTTPRequestHandler, directory=str(root_dir))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    base_url = f"http://127.0.0.1:{port}"

    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    try:
        print(f"[1] HTTP-сервер запущен: {base_url}")
        add_remote_url(base_url)

        # Проверка простого модуля из инструкции
        import myremotemodule  # type: ignore[import-not-found]

        print(f"[2] Модуль загружен из: {myremotemodule.__spec__.origin}")
        myremotemodule.myfoo()

        # Проверка нашего пакета OpenWeather из ЛР-1
        import openweather_artem38180 as ow  # type: ignore[import-not-found]

        print(f"[3] Пакет загружен из: {ow.__spec__.origin}")
        print(f"    Версия пакета: {ow.__version__}")

        def demo_http_get(url: str, timeout: float) -> Dict[str, Any]:
            # Мок-ответ, чтобы демонстрация работала без API-ключа и сети.
            # Чтобы сделать реальный запрос, просто уберите параметр http_get=...
            return {
                "name": "Moscow",
                "sys": {"country": "RU"},
                "main": {
                    "temp": -3.5,
                    "feels_like": -7.0,
                    "humidity": 78,
                    "pressure": 1018,
                },
                "wind": {"speed": 4.0},
                "weather": [{"main": "Snow", "description": "небольшой снег"}],
            }

        client = ow.OpenWeatherClient(
            api_key="DEMO_KEY",
            units="metric",
            lang="ru",
            http_get=demo_http_get,
        )
        weather = client.get_current_weather("Moscow")
        print(f"[4] Результат работы клиента: {ow.format_weather_summary(weather)}")
        print(f"[5] Проверка утилиты: 273.15 K = {ow.kelvin_to_celsius(273.15)} °C")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
