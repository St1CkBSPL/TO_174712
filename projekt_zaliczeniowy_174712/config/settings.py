"""Konfiguracja srodowiska testowego oraz stalych uruchomieniowych.

Domyslne wartosci mozna nadpisac zmiennymi srodowiskowymi
(np. BASE_URL, API_URL, BROWSER, HEADLESS=1) lub parametrami CLI pytest.
"""

from __future__ import annotations

import os
from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent
REPORTS_DIR: Path = PROJECT_ROOT / "reports"
SCREENSHOTS_DIR: Path = REPORTS_DIR / "screenshots"

DEFAULT_BASE_URL: str = os.getenv("BASE_URL", "http://localhost:3000").rstrip("/")
DEFAULT_API_URL: str = os.getenv("API_URL", "http://localhost:8000/api").rstrip("/")
DEFAULT_BROWSER: str = os.getenv("BROWSER", "chrome").lower()
DEFAULT_HEADLESS: bool = os.getenv("HEADLESS", "0") == "1"

# Czas oczekiwania dla mechanizmow WebDriverWait (sekundy)
DEFAULT_TIMEOUT: float = float(os.getenv("WAIT_TIMEOUT", "12"))
SHORT_TIMEOUT: float = float(os.getenv("SHORT_TIMEOUT", "4"))

# Rozdzielczosc okna przegladarki zapewniająca pełny widok pulpitu koordynatora (breakpoint xl)
WINDOW_WIDTH: int = 1440
WINDOW_HEIGHT: int = 960
