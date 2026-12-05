"""F3: Testy katalogu sprzetu, filtrowania, korekt stanow i transferow magazynowych."""

from __future__ import annotations

import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from data.test_data import (
    COORDINATOR_USER,
    EQUIPMENT_INVALID_STOCK_CASES,
    iso_date_offset,
    unique_label,
)
from pages.coordinator_nav import CoordinatorNav
from pages.login_page import LoginPage
from pages.map_page import MapPage
from pages.warehouse_page import WarehousePage


def _setup_event_with_warehouse_and_target(
    driver: WebDriver,
    base_url: str,
    create_target: bool = False,
) -> tuple[WarehousePage, str, str | None]:
    """Tworzy izolowane wydarzenie z punktem typu Magazyn (oraz opcjonalnym punktem docelowym)."""
    LoginPage(driver, base_url).open_login().login_as(COORDINATOR_USER)
    nav = CoordinatorNav(driver, base_url)
    nav.wait_until_loaded()

    day = iso_date_offset(3)
    nav.create_event(
        name=unique_label("Wydarzenie Magazyn"),
        start_date=day,
        end_date=day,
        location="Olsztyn — testy magazynu",
    )

    nav.navigate_to("Mapa")
    map_page = MapPage(driver, base_url)
    map_page.wait_until_loaded()

    warehouse_name = unique_label("Magazyn Testowy")
    map_page.create_zone(
        name=warehouse_name,
        zone_type="WAREHOUSE",
        latitude="53.783000",
        longitude="20.486000",
        offset_x=0,
        offset_y=0,
    )

    target_name: str | None = None
    if create_target:
        target_name = unique_label("Punkt Docelowy")
        map_page.create_zone(
            name=target_name,
            zone_type="FOOD_POINT",
            latitude="53.775000",
            longitude="20.470000",
            offset_x=90,
            offset_y=60,
        )

    nav.navigate_to("Magazyn")
    warehouse_page = WarehousePage(driver, base_url)
    warehouse_page.wait_until_loaded()
    return warehouse_page, warehouse_name, target_name


@pytest.mark.crud
def test_tc10_equipment_create_edit_and_stock_buttons(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-10: Dodanie zasobu, jego edycja oraz korekta dostepnego stanu przyciskami -/+."""
    warehouse_page, _, _ = _setup_event_with_warehouse_and_target(driver, base_url)

    initial_name = unique_label("Barierki Testowe")
    edited_name = unique_label("Barierki Stalowe")

    warehouse_page.create_equipment(
        name=initial_name,
        category="BARRIERS",
        unit="szt.",
        status="IN_WAREHOUSE",
        total_quantity=10,
        available_quantity=10,
    )
    assert warehouse_page.get_catalog_item_stock_text(initial_name) == "10 / 10"
    # Na gornej granicy (available == total) przycisk "+" musi byc nieaktywny
    assert not warehouse_page.is_increase_stock_enabled(initial_name)

    # Zmniejszenie i ponowne zwiekszenie stanu przyciskami -/+
    warehouse_page.click_decrease_stock(initial_name)
    warehouse_page.wait().until(
        lambda _: warehouse_page.get_catalog_item_stock_text(initial_name) == "9 / 10"
    )
    assert warehouse_page.is_increase_stock_enabled(initial_name)

    warehouse_page.click_increase_stock(initial_name)
    warehouse_page.wait().until(
        lambda _: warehouse_page.get_catalog_item_stock_text(initial_name) == "10 / 10"
    )

    # Edycja nazwy i stanu calkowitego zasobu
    warehouse_page.open_edit_equipment_modal(initial_name)
    warehouse_page.fill_equipment_form(
        name=edited_name,
        category="BARRIERS",
        unit="kpl.",
        status="IN_WAREHOUSE",
        total_quantity=12,
        available_quantity=10,
    )
    warehouse_page.submit_modal_form()
    warehouse_page.wait_for_modal_closed()

    assert warehouse_page.has_catalog_item(edited_name)
    assert warehouse_page.get_catalog_item_stock_text(edited_name) == "10 / 12"


@pytest.mark.validation
@pytest.mark.negative
@pytest.mark.parametrize(
    ("total_qty", "available_qty", "case_label"),
    EQUIPMENT_INVALID_STOCK_CASES,
    ids=[case[2] for case in EQUIPMENT_INVALID_STOCK_CASES],
)
def test_tc11_reject_equipment_when_available_exceeds_total(
    driver: WebDriver,
    base_url: str,
    total_qty: int,
    available_qty: int,
    case_label: str,
) -> None:
    """TC-11: Negatywny BVA — odrzucenie zasobu, gdy dostepna ilosc przekracza calkowita."""
    warehouse_page, _, _ = _setup_event_with_warehouse_and_target(driver, base_url)
    eq_name = unique_label(f"Bledny Stan {case_label}")

    warehouse_page.open_add_equipment_modal()
    warehouse_page.fill_equipment_form(
        name=eq_name,
        category="MEDICAL",
        total_quantity=total_qty,
        available_quantity=available_qty,
    )
    warehouse_page.submit_modal_form()

    error_text = warehouse_page.get_modal_error_text()
    assert "między 0 a stanem całkowitym" in error_text
    assert warehouse_page.is_visible(warehouse_page.MODAL_DIALOG)


@pytest.mark.smoke
def test_tc12_catalog_search_and_category_filtering(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-12: Wyszukiwanie tekstowe i filtrowanie katalogu po kategorii oraz pusty wynik."""
    warehouse_page, _, _ = _setup_event_with_warehouse_and_target(driver, base_url)

    medical_item = unique_label("Apteczka Medyczna")
    water_item = unique_label("Woda Mineralna")
    warehouse_page.create_equipment(
        name=medical_item,
        category="MEDICAL",
        total_quantity=8,
        available_quantity=8,
    )
    warehouse_page.create_equipment(
        name=water_item,
        category="WATER",
        total_quantity=50,
        available_quantity=50,
    )

    # Filtrowanie po kategorii "Wyposażenie medyczne"
    warehouse_page.filter_catalog(category="MEDICAL")
    visible_names = warehouse_page.get_visible_catalog_names()
    assert medical_item in visible_names
    assert water_item not in visible_names

    # Reset kategorii + wyszukiwanie tekstowe
    warehouse_page.filter_catalog(search="Woda Mineralna", category="ALL")
    visible_names = warehouse_page.get_visible_catalog_names()
    assert visible_names == [water_item]

    # Brak wynikow dla nieistniejacej frazy
    warehouse_page.filter_catalog(search="NIEISTNIEJACY_ZASOB_XYZ")
    assert warehouse_page.is_catalog_empty_visible()


@pytest.mark.crud
@pytest.mark.validation
def test_tc13_warehouse_transfer_positive_and_negative_bva(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-13: Transfer sprzetu miedzy punktami — przypadek pozytywny oraz bledy EP/BVA."""
    warehouse_page, source_zone, target_zone = _setup_event_with_warehouse_and_target(
        driver,
        base_url,
        create_target=True,
    )
    assert target_zone is not None

    eq_name = unique_label("Krotkofalowki")
    warehouse_page.create_equipment(
        name=eq_name,
        category="COMMUNICATION",
        total_quantity=10,
        available_quantity=10,
    )

    # Scenariusz negatywny 1 (EP): ten sam punkt zrodlowy i docelowy
    warehouse_page.open_transfer_modal()
    warehouse_page.fill_transfer_form(
        equipment_name=eq_name,
        source_zone_name=source_zone,
        target_zone_name=source_zone,
        quantity=2,
    )
    warehouse_page.submit_modal_form()
    assert "muszą być różne" in warehouse_page.get_modal_error_text()
    warehouse_page.close_modal()

    # Scenariusz negatywny 2 (BVA): przekroczenie dostepnego stanu (available + 1 = 11)
    warehouse_page.open_transfer_modal()
    warehouse_page.fill_transfer_form(
        equipment_name=eq_name,
        source_zone_name=source_zone,
        target_zone_name=target_zone,
        quantity=11,
    )
    warehouse_page.submit_modal_form()
    error_text = warehouse_page.get_modal_error_text()
    assert error_text != ""
    warehouse_page.close_modal()

    # Scenariusz pozytywny: poprawny transfer 4 sztuk z magazynu do punktu docelowego
    toast = warehouse_page.perform_transfer(
        equipment_name=eq_name,
        source_zone_name=source_zone,
        target_zone_name=target_zone,
        quantity=4,
        status="DEPLOYED",
    )
    assert "Transfer sprzętu został zapisany" in toast
    assert warehouse_page.get_inventory_quantity(eq_name, source_zone) == 6
    assert warehouse_page.get_inventory_quantity(eq_name, target_zone) == 4
