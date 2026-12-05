"""F2: Testy zarzadzania wydarzeniami (BVA dat) oraz pelnego CRUD punktow na mapie."""

from __future__ import annotations

import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from data.test_data import (
    COORDINATE_BVA_CASES,
    COORDINATOR_USER,
    iso_date_offset,
    unique_label,
)
from pages.coordinator_nav import CoordinatorNav
from pages.login_page import LoginPage
from pages.map_page import MapPage


def _login_coordinator_with_fresh_event(
    driver: WebDriver,
    base_url: str,
) -> tuple[CoordinatorNav, MapPage, str]:
    """Loguje koordynatora, tworzy izolowane wydarzenie i otwiera widok mapy."""
    LoginPage(driver, base_url).open_login().login_as(COORDINATOR_USER)
    nav = CoordinatorNav(driver, base_url)
    nav.wait_until_loaded()

    event_name = unique_label("Wydarzenie Mapa")
    today = iso_date_offset(1)
    nav.create_event(
        name=event_name,
        start_date=today,
        end_date=today,
        location="Olsztyn — testy automatyczne",
    )
    nav.navigate_to("Mapa")
    map_page = MapPage(driver, base_url)
    map_page.wait_until_loaded()
    return nav, map_page, event_name


@pytest.mark.crud
@pytest.mark.validation
def test_tc04_create_single_day_event_boundary(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-04: Utworzenie wydarzenia jednodniowego (wartosc brzegowa end_date == start_date)."""
    LoginPage(driver, base_url).open_login().login_as(COORDINATOR_USER)
    nav = CoordinatorNav(driver, base_url)
    nav.wait_until_loaded()

    event_name = unique_label("Bieg Jednodniowy")
    same_day = iso_date_offset(2)
    nav.create_event(
        name=event_name,
        start_date=same_day,
        end_date=same_day,
        location="Park Centralny, Olsztyn",
    )

    assert nav.get_active_event_name() == event_name


@pytest.mark.validation
@pytest.mark.negative
def test_tc05_reject_event_when_end_date_before_start_date(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-05: Negatywny BVA — odrzucenie wydarzenia, gdy data konca poprzedza poczatek."""
    LoginPage(driver, base_url).open_login().login_as(COORDINATOR_USER)
    nav = CoordinatorNav(driver, base_url)
    nav.wait_until_loaded()
    previous_event = nav.get_active_event_name()

    nav.open_new_event_modal()
    nav.fill_event_form(
        name=unique_label("Bledny Zakres Dat"),
        start_date=iso_date_offset(10),
        end_date=iso_date_offset(9),
        location="Olsztyn",
    )
    nav.submit_event_form()

    error_text = nav.get_modal_error_text()
    assert (
        "poprzedzać daty rozpoczęcia" in error_text
        or "wcześniejsza niż rozpoczęcia" in error_text
    )
    assert nav.is_visible(nav.MODAL_DIALOG)

    nav.close_modal()
    assert nav.get_active_event_name() == previous_event


@pytest.mark.crud
def test_tc06_create_map_zone_via_interactive_map(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-06: Dodanie nowego punktu na mapie Leaflet i weryfikacja panelu szczegolow."""
    _, map_page, _ = _login_coordinator_with_fresh_event(driver, base_url)

    zone_name = unique_label("Punkt Logistyczny")
    zone_desc = "Punkt utworzony poprzez klikniecie na mapie w tescie Selenium."
    map_page.create_zone(
        name=zone_name,
        zone_type="LOGISTICS",
        latitude="53.781200",
        longitude="20.482300",
        description=zone_desc,
    )

    assert map_page.get_selected_zone_name() == zone_name
    assert zone_desc in map_page.get_selected_zone_panel_text()
    assert map_page.get_markers_count() == 1


@pytest.mark.crud
def test_tc07_edit_existing_map_zone(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-07: Edycja nazwy i opisu istniejacego punktu na mapie."""
    _, map_page, _ = _login_coordinator_with_fresh_event(driver, base_url)

    initial_name = unique_label("Punkt Przed Edycja")
    updated_name = unique_label("Punkt Po Edycji")
    updated_desc = "Zaktualizowany opis punktu operacyjnego."

    map_page.create_zone(
        name=initial_name,
        zone_type="FOOD_POINT",
        latitude="53.779000",
        longitude="20.479000",
        description="Opis poczatkowy.",
    )
    map_page.edit_selected_zone(new_name=updated_name, new_description=updated_desc)

    assert map_page.get_selected_zone_name() == updated_name
    assert updated_desc in map_page.get_selected_zone_panel_text()


@pytest.mark.crud
def test_tc08_delete_map_zone_with_confirm_alert_dismiss_and_accept(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-08: Obsluga natywnego window.confirm — anulowanie zachowuje, a zgoda usuwa punkt."""
    _, map_page, _ = _login_coordinator_with_fresh_event(driver, base_url)

    zone_name = unique_label("Punkt Do Usuniecia")
    map_page.create_zone(
        name=zone_name,
        zone_type="SECURITY",
        latitude="53.775000",
        longitude="20.485000",
    )

    # Krok 1: Anulowanie w natywnym oknie confirm pozostawia punkt bez zmian
    dismiss_text = map_page.delete_selected_zone(accept=False)
    assert zone_name in dismiss_text
    assert map_page.get_selected_zone_name() == zone_name
    assert map_page.get_markers_count() == 1

    # Krok 2: Potwierdzenie usuniecia usuwa punkt z mapy
    accept_text = map_page.delete_selected_zone(accept=True)
    assert zone_name in accept_text
    map_page.find_visible(map_page.EMPTY_SELECTION_TITLE)
    assert map_page.get_markers_count() == 0


@pytest.mark.validation
@pytest.mark.parametrize(
    ("latitude", "longitude", "should_be_valid", "case_label"),
    COORDINATE_BVA_CASES,
    ids=[case[3] for case in COORDINATE_BVA_CASES],
)
def test_tc09_map_zone_coordinates_boundary_value_analysis(
    driver: WebDriver,
    base_url: str,
    latitude: str,
    longitude: str,
    should_be_valid: bool,
    case_label: str,
) -> None:
    """TC-09: Analiza wartosci brzegowych wspolrzednych geograficznych [-90, 90] i [-180, 180]."""
    _, map_page, _ = _login_coordinator_with_fresh_event(driver, base_url)
    zone_name = unique_label(f"BVA {case_label}")

    map_page.open_create_zone_modal()
    map_page.fill_zone_form(
        name=zone_name,
        zone_type="LOGISTICS",
        latitude=latitude,
        longitude=longitude,
        description=f"Przypadek BVA: {case_label}",
    )
    map_page.submit_zone_form()

    if should_be_valid:
        map_page.wait_for_modal_closed()
        assert map_page.get_selected_zone_name() == zone_name
    else:
        lat_valid, lat_msg = map_page.get_input_validation_state(map_page.ZONE_LAT_INPUT)
        lng_valid, lng_msg = map_page.get_input_validation_state(map_page.ZONE_LNG_INPUT)
        assert not (lat_valid and lng_valid)
        assert lat_msg or lng_msg
        assert map_page.is_visible(map_page.MODAL_DIALOG)
