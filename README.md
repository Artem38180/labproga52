# ЛР-2: Удаленный импорт Python-пакета (`openweather_artem38180`)

Репозиторий для сдачи ЛР-2 с реализацией удаленного импорта через `sys.path_hooks`, `PathEntryFinder` (`URLFinder`) и `Loader` (`URLLoader`).

- Пакет из ЛР-1 (GitHub): https://github.com/Artem38180/openweather-api-artem38180
- Пакет из ЛР-1 (TestPyPI): https://test.pypi.org/project/openweather-api-artem38180/

## Структура

- `remote_import.py` — реализация `url_hook`, `URLFinder`, `URLLoader`, а также `GitHubRawFinder`
- `root_for_http/` — каталог с простым модулем `myremotemodule.py` и пакетом `openweather_artem38180/` для раздачи по HTTP
- `demo_remote_import.py` — автономное демо: поднимает локальный HTTP-сервер и удаленно импортирует оба (модуль и пакет)
- `demo_github_import.py` — демо удаленного импорта пакета напрямую с `raw.githubusercontent.com`
- `test_remote_import.py` — автотесты удаленного импорта

## Запуск

### Вариант 1: Автономное демо (локальный HTTP-сервер внутри скрипта)

```bash
python demo_remote_import.py
```

### Вариант 2: Классический запуск через `http.server`

В первом терминале:

```bash
cd root_for_http
python -m http.server 8000
```

Во втором терминале (или интерактивном Python):

```python
from remote_import import add_remote_url

add_remote_url("http://localhost:8000")

import myremotemodule
myremotemodule.myfoo()

import openweather_artem38180 as ow
print(ow.__version__, ow.kelvin_to_celsius(273.15))
```

### Вариант 3: Удаленный импорт напрямую с GitHub (работает и на Replit)

```bash
python demo_github_import.py
```

(Чтобы сделать настоящий запрос в OpenWeather API, задайте переменную окружения `OPENWEATHER_API_KEY`.)

## Запуск тестов

```bash
python -m unittest test_remote_import.py -v
```
