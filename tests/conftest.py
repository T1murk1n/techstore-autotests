"""Общие фикстуры Playwright, тестовый HTTP-сервер и артефакты ошибок."""

from __future__ import annotations

import os
import re
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Generator
from urllib.error import URLError
from urllib.request import urlopen

import pytest
from playwright.sync_api import Browser, BrowserContext, Page, Playwright, expect, sync_playwright

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WEBSITE_DIR = PROJECT_ROOT / "website"
REPORTS_DIR = PROJECT_ROOT / "reports"
FAILURES_DIR = REPORTS_DIR / "failures"


def pytest_addoption(parser: pytest.Parser) -> None:
    """Параметры запуска браузера для локальной разработки и CI."""
    group = parser.getgroup("techstore")
    group.addoption(
        "--headed",
        action="store_true",
        default=False,
        help="Показывать окно Chromium вместо headless-режима.",
    )
    group.addoption(
        "--slowmo",
        action="store",
        type=int,
        default=0,
        help="Добавить задержку (мс) после действий Playwright.",
    )
    group.addoption(
        "--chromium-executable",
        action="store",
        default=os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"),
        help="Необязательный путь к установленному Chromium/Chrome.",
    )


@pytest.fixture(scope="session")
def base_url() -> Generator[str, None, None]:
    """Поднимает настоящий HTTP-сервер на свободном порту на весь прогон.

    Это избавляет от ручного запуска сервера и делает тот же способ запуска
    пригодным для будущего GitHub Actions runner.
    """
    if not WEBSITE_DIR.is_dir():
        raise RuntimeError(f"Не найдена папка сайта: {WEBSITE_DIR}")

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    command = [
        sys.executable,
        "-m",
        "http.server",
        str(port),
        "--bind",
        "127.0.0.1",
        "--directory",
        str(WEBSITE_DIR),
    ]
    creationflags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
    server = subprocess.Popen(
        command,
        cwd=PROJECT_ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )
    url = f"http://127.0.0.1:{port}"

    deadline = time.monotonic() + 15
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        if server.poll() is not None:
            raise RuntimeError("Локальный HTTP-сервер завершился до запуска тестов.")
        try:
            with urlopen(url, timeout=1) as response:
                if response.status == 200:
                    break
        except (URLError, TimeoutError, OSError) as exc:
            last_error = exc
        time.sleep(0.2)
    else:
        server.terminate()
        raise RuntimeError(f"Не удалось запустить HTTP-сервер: {last_error}")

    yield url

    server.terminate()
    try:
        server.wait(timeout=5)
    except subprocess.TimeoutExpired:
        server.kill()
        server.wait(timeout=5)


@pytest.fixture(scope="session")
def playwright_instance() -> Generator[Playwright, None, None]:
    with sync_playwright() as playwright:
        yield playwright


@pytest.fixture(scope="session")
def browser(
    playwright_instance: Playwright, request: pytest.FixtureRequest
) -> Generator[Browser, None, None]:
    """Один Chromium на сессию; каждый тест получает отдельный контекст."""
    executable = request.config.getoption("--chromium-executable")
    launch_options: dict[str, object] = {
        "headless": not request.config.getoption("--headed"),
        "slow_mo": request.config.getoption("--slowmo"),
    }
    if executable:
        launch_options["executable_path"] = executable

    instance = playwright_instance.chromium.launch(**launch_options)
    yield instance
    instance.close()


@pytest.fixture

def context(browser: Browser, request: pytest.FixtureRequest) -> Generator[BrowserContext, None, None]:
    """Изолированный browser context и запись trace для каждого теста."""
    context = browser.new_context(
        viewport={"width": 1440, "height": 1000},
        locale="ru-RU",
        color_scheme="light",
        reduced_motion="reduce",
    )
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    yield context

    report = getattr(request.node, "rep_call", None)
    if report is not None and report.failed:
        FAILURES_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = re.sub(r"[^a-zA-Z0-9_.-]+", "_", request.node.nodeid).strip("_")
        trace_path = FAILURES_DIR / f"{safe_name}-trace.zip"
        try:
            context.tracing.stop(path=str(trace_path))
            report.user_properties.append(("playwright_trace", str(trace_path.relative_to(PROJECT_ROOT))))
        except Exception as exc:  # noqa: BLE001 - teardown must still close browser resources
            report.user_properties.append(("trace_error", str(exc)))
    else:
        context.tracing.stop()
    context.close()


@pytest.fixture

def page(context: BrowserContext) -> Generator[Page, None, None]:
    page = context.new_page()
    page.set_default_timeout(5_000)
    expect.set_options(timeout=5_000)
    yield page


@pytest.fixture

def browser_errors(page: Page) -> list[str]:
    """Собирает необработанные JavaScript-ошибки на текущей странице."""
    errors: list[str] = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    return errors


@pytest.fixture

def app(page: Page, base_url: str, browser_errors: list[str]):
    """Открывает чистый магазин и возвращает набор Page Object."""
    # Для каждого теста создаётся новый BrowserContext, поэтому storage изолирован.
    # Не очищаем его скриптом на каждой навигации: reload должен сохранять корзину.
    page.goto(base_url, wait_until="domcontentloaded")
    expect(page.get_by_test_id("products-count")).to_have_text("8 товаров")

    from tests.pages.storefront import Storefront

    storefront = Storefront(page)
    storefront.browser_errors = browser_errors
    return storefront


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]):
    """Сохраняет статус фазы call для последующего сохранения trace."""
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)

    # Проверяем необработанные JavaScript-ошибки во всех сценариях, а не только
    # в отдельном диагностическом тесте. Такой сбой также попадает в trace.
    if report.when == "call" and report.passed:
        storefront = getattr(item, "funcargs", {}).get("app")
        errors = getattr(storefront, "browser_errors", []) if storefront else []
        if errors:
            report.outcome = "failed"
            report.longrepr = "Uncaught JavaScript errors detected:\n" + "\n".join(errors)


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Весь набор является регрессионным; smoke — дополнительная критичная подвыборка."""
    regression_marker = pytest.mark.regression
    for item in items:
        item.add_marker(regression_marker)
