"""F4: Testy harmonogramu zmian, walidacji okien czasowych i reguly kolizji (BVA)."""

from __future__ import annotations

from uuid import uuid4

import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from data.test_data import (
    COORDINATOR_USER,
    INVALID_SHIFT_WINDOW_CASES,
    VOLUNTEER_MAJA,
    VOLUNTEER_TOMASZ,
    iso_date_offset,
    local_datetime_offset,
    unique_label,
)
from pages.coordinator_nav import CoordinatorNav
from pages.login_page import LoginPage
from pages.map_page import MapPage
from pages.schedule_page import SchedulePage


def _setup_event_for_schedule(
    driver: WebDriver,
    base_url: str,
) -> tuple[SchedulePage, str, int]:
    """Tworzy izolowane wydarzenie z punktem i zwraca unikalny przyszly dzien dla testu."""
    LoginPage(driver, base_url).open_login().login_as(COORDINATOR_USER)
    nav = CoordinatorNav(driver, base_url)
    nav.wait_until_loaded()

    unique_day_offset = 40 + (int(uuid4().hex[:4], 16) % 1500)
    event_day = iso_date_offset(unique_day_offset)
    nav.create_event(
        name=unique_label("Wydarzenie Grafik"),
        start_date=event_day,
        end_date=event_day,
        location="Olsztyn — testy grafiku",
    )

    nav.navigate_to("Mapa")
    map_page = MapPage(driver, base_url)
    map_page.wait_until_loaded()
    zone_name = unique_label("Punkt Dyzurowy")
    map_page.create_zone(
        name=zone_name,
        zone_type="START_FINISH",
        latitude="53.778000",
        longitude="20.480000",
    )

    nav.navigate_to("Harmonogram")
    schedule_page = SchedulePage(driver, base_url)
    schedule_page.wait_until_loaded()
    return schedule_page, zone_name, unique_day_offset


@pytest.mark.crud
def test_tc14_create_assigned_and_open_shifts(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-14: Utworzenie zmiany przypisanej do wolontariusza oraz zmiany otwartej."""
    schedule_page, zone_name, day_offset = _setup_event_for_schedule(driver, base_url)

    assigned_title = unique_label("Dyzur Obsadzony")
    open_title = unique_label("Dyzur Otwarty")

    toast_assigned = schedule_page.create_shift(
        title=assigned_title,
        role_name="Koordynator punktu",
        zone_name=zone_name,
        volunteer_name=VOLUNTEER_MAJA,
        start_time=local_datetime_offset(days=day_offset, hour=8, minute=0),
        end_time=local_datetime_offset(days=day_offset, hour=11, minute=0),
    )
    assert "Zmiana została dodana" in toast_assigned
    assert schedule_page.has_shift(assigned_title)
    assert schedule_page.get_shift_status_badge(assigned_title) == "Obsadzona"

    toast_open = schedule_page.create_shift(
        title=open_title,
        role_name="Porzadkowy",
        zone_name=zone_name,
        volunteer_name=None,
        start_time=local_datetime_offset(days=day_offset, hour=12, minute=0),
        end_time=local_datetime_offset(days=day_offset, hour=15, minute=0),
    )
    assert "Zmiana została dodana" in toast_open
    assert schedule_page.has_shift(open_title)
    assert schedule_page.get_shift_status_badge(open_title) == "Otwarta"


@pytest.mark.validation
@pytest.mark.negative
@pytest.mark.parametrize(
    ("start_hour", "end_hour", "case_label"),
    INVALID_SHIFT_WINDOW_CASES,
    ids=[case[2] for case in INVALID_SHIFT_WINDOW_CASES],
)
def test_tc15_reject_invalid_shift_time_window_bva(
    driver: WebDriver,
    base_url: str,
    start_hour: int,
    end_hour: int,
    case_label: str,
) -> None:
    """TC-15: Negatywny BVA — odrzucenie zmiany, gdy koniec <= poczatek."""
    schedule_page, zone_name, day_offset = _setup_event_for_schedule(driver, base_url)

    start_str = local_datetime_offset(days=day_offset, hour=start_hour % 24, minute=0)
    end_str = local_datetime_offset(days=day_offset, hour=end_hour % 24, minute=0)
    if start_hour > end_hour:
        start_str = local_datetime_offset(days=day_offset, hour=14, minute=0)
        end_str = local_datetime_offset(days=day_offset, hour=12, minute=0)

    schedule_page.open_create_shift_modal()
    schedule_page.fill_shift_form(
        title=unique_label(f"Bledna Zmiana {case_label}"),
        role_name="Tester",
        zone_name=zone_name,
        volunteer_name=None,
        start_time=start_str,
        end_time=end_str,
    )
    schedule_page.submit_shift_form()

    error_text = schedule_page.get_modal_error_text()
    assert (
        "przypadać po jej rozpoczęciu" in error_text
        or "późniejszy niż rozpoczęcia" in error_text
    )
    assert schedule_page.is_visible(schedule_page.MODAL_DIALOG)


@pytest.mark.validation
def test_tc16_shift_overlap_conflict_and_adjacent_half_open_boundary(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-16: BVA przedzialow polotwartych — kolizja jest blokowana, a styk 12:00-12:00 dozwolony."""
    schedule_page, zone_name, day_offset = _setup_event_for_schedule(driver, base_url)

    base_title = unique_label("Zmiana Bazowa 09-12")
    conflict_title = unique_label("Zmiana Kolidujaca 11-13")
    adjacent_title = unique_label("Zmiana Stykajaca 12-15")

    # Zmiana bazowa: 09:00 - 12:00
    schedule_page.create_shift(
        title=base_title,
        role_name="Obsluga trasy",
        zone_name=zone_name,
        volunteer_name=VOLUNTEER_TOMASZ,
        start_time=local_datetime_offset(days=day_offset, hour=9, minute=0),
        end_time=local_datetime_offset(days=day_offset, hour=12, minute=0),
    )

    # Przypadek negatywny: nakladanie sie 11:00 - 13:00 dla tego samego wolontariusza
    schedule_page.open_create_shift_modal()
    schedule_page.fill_shift_form(
        title=conflict_title,
        role_name="Obsluga trasy",
        zone_name=zone_name,
        volunteer_name=VOLUNTEER_TOMASZ,
        start_time=local_datetime_offset(days=day_offset, hour=11, minute=0),
        end_time=local_datetime_offset(days=day_offset, hour=13, minute=0),
    )
    schedule_page.submit_shift_form()
    conflict_error = schedule_page.get_modal_error_text()
    assert "Kolizja harmonogramu" in conflict_error
    schedule_page.close_modal()
    assert not schedule_page.has_shift(conflict_title)

    # Wartosc brzegowa pozytywna: zmiana stykajaca sie dokladnie na granicy 12:00 - 15:00
    toast = schedule_page.create_shift(
        title=adjacent_title,
        role_name="Obsluga mety",
        zone_name=zone_name,
        volunteer_name=VOLUNTEER_TOMASZ,
        start_time=local_datetime_offset(days=day_offset, hour=12, minute=0),
        end_time=local_datetime_offset(days=day_offset, hour=15, minute=0),
    )
    assert "Zmiana została dodana" in toast
    assert schedule_page.has_shift(adjacent_title)
