"""Удаленный импорт Python-модулей и пакетов по HTTP/HTTPS.

Реализация основана на механизме `sys.path_hooks`, `PathEntryFinder`
и `Loader` из стандартной библиотеки `importlib` (PEP 302 / PEP 451).

Поддерживаются:
1. Классический импорт с HTTP-сервера с HTML-листингом каталога
   (например, `python -m http.server 8000`) через `url_hook`,
   `URLFinder` и `URLLoader` — работает и для отдельных `.py`-модулей,
   и для многофайловых пакетов с относительными импортами.
2. Импорт пакета напрямую с GitHub Raw (`raw.githubusercontent.com`)
   через `GitHubRawFinder` (где HTML-листинг каталога недоступен).
"""

from importlib.abc import Loader, MetaPathFinder, PathEntryFinder
from importlib.machinery import ModuleSpec
from importlib.util import spec_from_loader
import re
import sys
from typing import Dict, List, Optional, Set
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

_HREF_PATTERN = re.compile(r'href="([^"]+)"')
_PY_MODULE_PATTERN = re.compile(r"^([a-zA-Z_][a-zA-Z0-9_]*)\.py$")
_DIR_PATTERN = re.compile(r"^([a-zA-Z_][a-zA-Z0-9_]*)/$")


def _fetch_text(url: str, timeout: float = 10.0) -> str:
    """Скачать текстовое содержимое по URL."""
    request = Request(url, headers={"User-Agent": "python-remote-import/1.0"})
    with urlopen(request, timeout=timeout) as response:
        return response.read().decode("utf-8")


class URLLoader(Loader):
    """Загрузчик исходного кода модуля или пакета по URL."""

    def create_module(self, spec: ModuleSpec):  # type: ignore[override]
        return None  # Используем стандартное создание модуля Python

    def exec_module(self, module) -> None:  # type: ignore[override]
        spec = module.__spec__
        if spec is None or not spec.origin:
            raise ImportError(f"У модуля {module.__name__} отсутствует origin URL")
        source = _fetch_text(spec.origin)
        code = compile(source, spec.origin, mode="exec")
        exec(code, module.__dict__)


class URLFinder(PathEntryFinder):
    """Искатель модулей и пакетов по HTML-листингу HTTP-сервера."""

    def __init__(
        self,
        url: str,
        modules: Set[str],
        packages: Set[str],
    ) -> None:
        self.url = url.rstrip("/")
        self.modules = modules
        self.packages = packages

    def find_spec(
        self,
        fullname: str,
        target: Optional[object] = None,
    ) -> Optional[ModuleSpec]:
        short_name = fullname.rpartition(".")[2]

        if short_name in self.modules:
            origin = f"{self.url}/{short_name}.py"
            loader = URLLoader()
            return spec_from_loader(fullname, loader, origin=origin, is_package=False)

        if short_name in self.packages:
            pkg_url = f"{self.url}/{short_name}"
            origin = f"{pkg_url}/__init__.py"
            loader = URLLoader()
            spec = spec_from_loader(fullname, loader, origin=origin, is_package=True)
            if spec is not None:
                spec.submodule_search_locations = [pkg_url]
            return spec

        return None


def _parse_directory_listing(html: str) -> tuple:
    """Извлечь имена .py-модулей и подкаталогов (потенциальных пакетов) из HTML."""
    modules: Set[str] = set()
    packages: Set[str] = set()

    for href in _HREF_PATTERN.findall(html):
        if href.startswith("?") or href.startswith("/") or href == "../":
            continue
        py_match = _PY_MODULE_PATTERN.match(href)
        if py_match:
            mod_name = py_match.group(1)
            if mod_name != "__init__":
                modules.add(mod_name)
            continue
        dir_match = _DIR_PATTERN.match(href)
        if dir_match:
            dir_name = dir_match.group(1)
            if not dir_name.startswith("__"):
                packages.add(dir_name)

    return modules, packages


def url_hook(some_str: str) -> URLFinder:
    """Хук для `sys.path_hooks`, обрабатывающий HTTP/HTTPS-каталоги."""
    if not some_str.startswith(("http://", "https://")):
        raise ImportError(f"Не HTTP/HTTPS путь: {some_str}")

    try:
        html = _fetch_text(some_str)
    except (URLError, HTTPError, OSError) as exc:
        raise ImportError(f"Не удалось получить листинг по адресу {some_str}: {exc}") from exc

    modules, packages = _parse_directory_listing(html)
    if not modules and not packages:
        raise ImportError(f"По адресу {some_str} не найдено Python-модулей или пакетов")

    return URLFinder(some_str, modules=modules, packages=packages)


def install_url_hook() -> None:
    """Зарегистрировать `url_hook` в `sys.path_hooks` (если ещё не добавлен)."""
    if url_hook not in sys.path_hooks:
        sys.path_hooks.append(url_hook)
    sys.path_importer_cache.clear()


def add_remote_url(url: str) -> None:
    """Включить удаленный импорт и добавить URL в `sys.path`."""
    install_url_hook()
    normalized = url.rstrip("/")
    if normalized not in sys.path:
        sys.path.append(normalized)
    sys.path_importer_cache.pop(normalized, None)


class GitHubRawFinder(MetaPathFinder):
    """MetaPathFinder для удаленного импорта пакета с raw.githubusercontent.com.

    GitHub Raw не отдаёт HTML-листинг каталога, поэтому здесь указывается
    список подмодулей (или выполняется проверка доступности по URL).
    """

    def __init__(
        self,
        raw_base_url: str,
        package_name: str,
        submodules: Optional[List[str]] = None,
    ) -> None:
        self.raw_base_url = raw_base_url.rstrip("/")
        self.package_name = package_name
        self.submodules = set(submodules or [])
        self._loader = URLLoader()
        self._spec_cache: Dict[str, Optional[ModuleSpec]] = {}

    def find_spec(
        self,
        fullname: str,
        path: Optional[object],
        target: Optional[object] = None,
    ) -> Optional[ModuleSpec]:
        if fullname != self.package_name and not fullname.startswith(f"{self.package_name}."):
            return None

        if fullname in self._spec_cache:
            return self._spec_cache[fullname]

        rel_path = fullname.replace(".", "/")
        if fullname == self.package_name:
            origin = f"{self.raw_base_url}/{rel_path}/__init__.py"
            spec = spec_from_loader(fullname, self._loader, origin=origin, is_package=True)
            if spec is not None:
                spec.submodule_search_locations = [f"{self.raw_base_url}/{rel_path}"]
            self._spec_cache[fullname] = spec
            return spec

        sub_name = fullname[len(self.package_name) + 1 :]
        if self.submodules and sub_name not in self.submodules:
            self._spec_cache[fullname] = None
            return None

        origin = f"{self.raw_base_url}/{rel_path}.py"
        spec = spec_from_loader(fullname, self._loader, origin=origin, is_package=False)
        self._spec_cache[fullname] = spec
        return spec


def register_github_package(
    raw_base_url: str,
    package_name: str,
    submodules: Optional[List[str]] = None,
) -> GitHubRawFinder:
    """Подключить удаленный импорт пакета с GitHub Raw."""
    finder = GitHubRawFinder(
        raw_base_url=raw_base_url,
        package_name=package_name,
        submodules=submodules,
    )
    sys.meta_path.append(finder)
    return finder
