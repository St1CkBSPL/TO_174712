"""Dane testowe oddzielone od logiki testow (klasy rownowaznosci i wartosci brzegowe)."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from uuid import uuid4

# Profile demonstracyjne zasilane przez backend/seed.py
COORDINATOR_USER: str = "Marek Kowalski"
ADMIN_USER: str = "Anna Administrator"
VOLUNTEER_OLA: str = "Aleksandra Nowak"
VOLUNTEER_PIOTR: str = "Piotr Wiśniewski"
VOLUNTEER_MAJA: str = "Maja Zielińska"
VOLUNTEER_TOMASZ: str = "Tomasz Wójcik"

DEFAULT_EVENT_NAME: str = "Bieg uliczny / Wydarzenie masowe w Olsztynie"
SEEDED_ZONE_START: str = "Punkt Start/Meta"
SEEDED_ZONE_WAREHOUSE: str = "Magazyn Główny"

# Zestaw do TC-01: filtrowanie profili po rolach (etykieta filtra, oczekiwana rola na kartach, min. liczba)
ROLE_FILTER_CASES: list[tuple[str, str | None, int]] = [
    ("Koordynator", "Koordynator", 1),
    ("Wolontariusz", "Wolontariusz", 6),
    ("Administrator", "Administrator", 1),
    ("Wszyscy", None, 8),
]

# Zestaw BVA/EP do TC-09: walidacja wartosci brzegowych wspolrzednych geograficznych
# (latitude, longitude, should_be_valid, case_label)
COORDINATE_BVA_CASES: list[tuple[str, str, bool, str]] = [
    ("-90", "0", True, "lat_min_boundary_valid"),
    ("90", "180", True, "lat_max_lng_max_boundary_valid"),
    ("0", "-180", True, "lng_min_boundary_valid"),
    ("-90.01", "20.48", False, "lat_below_min_invalid"),
    ("90.01", "20.48", False, "lat_above_max_invalid"),
    ("53.78", "-180.01", False, "lng_below_min_invalid"),
    ("53.78", "180.01", False, "lng_above_max_invalid"),
]

# Zestaw BVA do TC-11: niepoprawne relacje dostepna > calkowita w katalogu zasobow
EQUIPMENT_INVALID_STOCK_CASES: list[tuple[int, int, str]] = [
    (10, 11, "available_exceeds_total_by_one"),
    (0, 1, "zero_total_positive_available"),
]

# Zestaw BVA do TC-15: niepoprawne okna czasowe zmian (start_offset_h, end_offset_h)
INVALID_SHIFT_WINDOW_CASES: list[tuple[int, int, str]] = [
    (24, 24, "end_equals_start_boundary"),
    (26, 24, "end_before_start"),
]


def unique_label(prefix: str) -> str:
    """Generuje unikalna nazwe testowa zapewniajaca niezaleznosc i powtarzalnosc testow."""
    return f"{prefix} {uuid4().hex[:6].upper()}"


def iso_date_offset(days_from_today: int) -> str:
    """Zwraca date w formacie YYYY-MM-DD przesunieta o wskazana liczbe dni od dzis."""
    return (date.today() + timedelta(days=days_from_today)).isoformat()


def local_datetime_offset(days: int = 1, hour: int = 10, minute: int = 0) -> str:
    """Zwraca lokalna date i godzine w formacie akceptowanym przez input datetime-local."""
    target = datetime.now().replace(
        hour=hour,
        minute=minute,
        second=0,
        microsecond=0,
    ) + timedelta(days=days)
    return target.strftime("%Y-%m-%dT%H:%M")
