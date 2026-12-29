"""Автотесты механизма удаленного импорта (ЛР-2)."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys
import threading
import unittest

from remote_import import add_remote_url, url_hook


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


class TestRemoteImport(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        root_dir = Path(__file__).resolve().parent / "root_for_http"
        handler = partial(_QuietHandler, directory=str(root_dir))
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        cls.port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        add_remote_url(cls.base_url)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        if cls.base_url in sys.path:
            sys.path.remove(cls.base_url)
        sys.path_importer_cache.pop(cls.base_url, None)

    def tearDown(self) -> None:
        for name in list(sys.modules):
            if name == "myremotemodule" or name == "openweather_artem38180" or name.startswith(
                "openweather_artem38180."
            ):
                del sys.modules[name]

    def test_url_hook_rejects_local_path(self) -> None:
        with self.assertRaises(ImportError):
            url_hook("C:/some/local/path")

    def test_remote_single_module_import(self) -> None:
        import myremotemodule  # type: ignore[import-not-found]

        self.assertTrue(myremotemodule.__spec__.origin.startswith(self.base_url))
        result = myremotemodule.myfoo()
        self.assertIn("Artem38180", result)

    def test_remote_openweather_package_import_and_usage(self) -> None:
        import openweather_artem38180 as ow  # type: ignore[import-not-found]

        self.assertTrue(ow.__spec__.origin.startswith(self.base_url))
        self.assertEqual(ow.__version__, "0.1.0")
        self.assertEqual(ow.kelvin_to_celsius(273.15), 0.0)

        def fake_get(url: str, timeout: float):
            return {
                "name": "Moscow",
                "sys": {"country": "RU"},
                "main": {"temp": 12.5, "feels_like": 11.0, "humidity": 60, "pressure": 1015},
                "wind": {"speed": 2.5},
                "weather": [{"main": "Clear", "description": "ясно"}],
            }

        client = ow.OpenWeatherClient("demo-key", http_get=fake_get)
        weather = client.get_current_weather("Moscow")
        summary = ow.format_weather_summary(weather)
        self.assertIn("Moscow, RU: 12.5°C", summary)


if __name__ == "__main__":
    unittest.main()
