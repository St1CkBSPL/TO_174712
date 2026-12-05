"""Konfiguracja pytest, fixtures WebDriver oraz raportowanie zrzutow ekranu.

Zapewnia niezalezne uruchamianie i zamykanie przegladarki dla kazdego testu,
obsluge przegladarek Chrome i Firefox oraz automatyczne zapisywanie zrzutow
ekranu przy niepowodzeniu testu (z osadzeniem w raporcie pytest-html).
"""

from __future__ import annotations

import base64
import re
from datetime import datetime
from typing import Iterator

import pytest
import requests
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver

from config.settings import (
    DEFAULT_API_URL,
    DEFAULT_BASE_URL,
    DEFAULT_BROWSER,
    DEFAULT_HEADLESS,
    SCREENSHOTS_DIR,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)


def pytest_addoption(parser: pytest.Parser) -> None:
    """Dodaje parametry uruchomieniowe projektu testowego do CLI pytest."""
    parser.addoption(
        "--base-url",
        action="store",
        default=DEFAULT_BASE_URL,
        help="Adres URL testowanej aplikacji frontendowej EventFlow.",
    )
    parser.addoption(
        "--api-url",
        action="store",
        default=DEFAULT_API_URL,
        help="Adres URL API backendu sluzacy do weryfikacji gotowosci srodowiska.",
    )
    parser.addoption(
        "--browser",
        action="store",
        default=DEFAULT_BROWSER,
        choices=("chrome", "firefox"),
        help="Przegladarka wykorzystywana przez Selenium WebDriver.",
    )
    parser.addoption(
        "--headless",
        action="store_true",
        default=DEFAULT_HEADLESS,
        help="Uruchomienie przegladarki w trybie bezokienkowym (headless).",
    )


@pytest.fixture(scope="session")
def base_url(request: pytest.FixtureRequest) -> str:
    """Zwraca bazowy adres URL aplikacji frontendowej."""
    return str(request.config.getoption("--base-url")).rstrip("/")


@pytest.fixture(scope="session", autouse=True)
def verify_app_running(request: pytest.FixtureRequest, base_url: str) -> None:
    """Sprawdza przed startem testow, czy frontend i backend EventFlow odpowiadaja."""
    api_url = str(request.config.getoption("--api-url")).rstrip("/")
    try:
        frontend_resp = requests.get(base_url, timeout=5)
        frontend_resp.raise_for_status()
    except requests.RequestException as exc:
        pytest.exit(
            f"Frontend EventFlow nie odpowiada pod adresem {base_url}. "
            f"Uruchom aplikacje przed startem testow. Szczegoly: {exc}",
            returncode=2,
        )

    try:
        health_resp = requests.get(f"{api_url}/health", timeout=5)
        health_resp.raise_for_status()
    except requests.RequestException as exc:
        pytest.exit(
            f"Backend API EventFlow nie odpowiada pod adresem {api_url}/health. "
            f"Uruchom backend przed startem testow. Szczegoly: {exc}",
            returncode=2,
        )


def _create_webdriver(browser: str, headless: bool) -> WebDriver:
    """Tworzy instancje przegladarki Selenium z wylaczonym oczekiwaniem niejawnym."""
    if browser == "firefox":
        options = webdriver.FirefoxOptions()
        if headless:
            options.add_argument("-headless")
        driver: WebDriver = webdriver.Firefox(options=options)
        driver.set_window_size(WINDOW_WIDTH, WINDOW_HEIGHT)
    else:
        options = webdriver.ChromeOptions()
        if headless:
            options.add_argument("--headless=new")
        options.add_argument(f"--window-size={WINDOW_WIDTH},{WINDOW_HEIGHT}")
        options.add_argument("--disable-gpu")
        options.add_argument("--no-sandbox")
        options.add_argument("--lang=pl-PL")
        driver = webdriver.Chrome(options=options)
        driver.set_window_size(WINDOW_WIDTH, WINDOW_HEIGHT)

    # Synchronizacja wylacznie poprzez oczekiwanie jawne (WebDriverWait)
    driver.implicitly_wait(0)
    return driver


@pytest.fixture
def driver(request: pytest.FixtureRequest) -> Iterator[WebDriver]:
    """Dostarcza swieza instancje WebDriver dla kazdego testu i zamyka ja po zakonczeniu."""
    browser = str(request.config.getoption("--browser")).lower()
    headless = bool(request.config.getoption("--headless"))
    drv = _create_webdriver(browser=browser, headless=headless)
    try:
        yield drv
    finally:
        drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(
    item: pytest.Item,
    call: pytest.CallInfo[object],
) -> Iterator[None]:
    """Zapisuje zrzut ekranu przy bledzie testu i osadza go w raporcie pytest-html."""
    outcome = yield
    report = outcome.get_result()

    if report.when in ("setup", "call") and report.failed:
        drv: WebDriver | None = item.funcargs.get("driver")
        if drv is None:
            return

        SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = re.sub(r"[^\w.-]", "_", item.name)
        screenshot_path = SCREENSHOTS_DIR / f"{timestamp}_{safe_name}.png"

        try:
            # Jesli w momencie bledu otwarty jest natywny alert, zamknij go przed zrzutem
            try:
                drv.switch_to.alert.dismiss()
            except Exception:
                pass

            drv.save_screenshot(str(screenshot_path))
            pytest_html = item.config.pluginmanager.getplugin("html")
            if pytest_html is not None:
                encoded = base64.b64encode(screenshot_path.read_bytes()).decode("ascii")
                extra = list(getattr(report, "extras", []))
                extra.append(pytest_html.extras.png(encoded, name=screenshot_path.name))
                report.extras = extra
        except Exception:
            # Blad zapisu zrzutu ekranu nie moze przeslonic raportu bledu testu
            pass
