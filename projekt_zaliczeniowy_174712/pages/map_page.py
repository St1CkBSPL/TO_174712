"""Obiekt strony widoku mapy wydarzenia i operacji CRUD na punktach."""

from __future__ import annotations

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage, Locator


class MapPage(BasePage):
    """Reprezentuje widok 'Mapa wydarzenia' w panelu koordynatora."""

    HEADING: Locator = (By.XPATH, "//h1[normalize-space()='Mapa wydarzenia']")
    ADD_MODE_BTN: Locator = (
        By.XPATH,
        "//button[contains(normalize-space(), 'Dodaj punkt') "
        "or contains(normalize-space(), 'Anuluj dodawanie')]",
    )
    ADDING_BANNER: Locator = (
        By.XPATH,
        "//div[contains(normalize-space(), 'Tryb dodawania jest aktywny')]",
    )
    MAP_CONTAINER: Locator = (By.CSS_SELECTOR, ".leaflet-container")
    MARKERS: Locator = (By.CSS_SELECTOR, ".event-marker")

    # Panel szczegolow wybranego punktu
    SELECTED_ZONE_TITLE: Locator = (
        By.XPATH,
        "//p[normalize-space()='Szczegóły punktu']/following-sibling::h2",
    )
    SELECTED_ZONE_PANEL: Locator = (
        By.XPATH,
        "//section[.//p[normalize-space()='Szczegóły punktu']]",
    )
    EMPTY_SELECTION_TITLE: Locator = (
        By.XPATH,
        "//p[normalize-space()='Wybierz punkt']",
    )
    EDIT_ZONE_BTN: Locator = (
        By.XPATH,
        "//section[.//p[normalize-space()='Szczegóły punktu']]"
        "//button[contains(normalize-space(), 'Edytuj')]",
    )
    DELETE_ZONE_BTN: Locator = (
        By.XPATH,
        "//section[.//p[normalize-space()='Szczegóły punktu']]"
        "//button[contains(normalize-space(), 'Usuń')]",
    )

    # Pola modala dodawania / edycji punktu
    ZONE_NAME_INPUT: Locator = (By.ID, "zone-name")
    ZONE_TYPE_SELECT: Locator = (By.ID, "zone-type")
    ZONE_LAT_INPUT: Locator = (By.ID, "zone-latitude")
    ZONE_LNG_INPUT: Locator = (By.ID, "zone-longitude")
    ZONE_DESC_INPUT: Locator = (By.ID, "zone-description")
    MODAL_SUBMIT_BTN: Locator = (By.CSS_SELECTOR, "div[role='dialog'] button[type='submit']")

    def __init__(self, driver: WebDriver, base_url: str) -> None:
        super().__init__(driver, base_url)

    def wait_until_loaded(self) -> None:
        """Czeka na wyrenderowanie naglowka oraz kontenera mapy Leaflet."""
        self.find_visible(self.HEADING)
        self.find_visible(self.MAP_CONTAINER)

    def open_create_zone_modal(self, offset_x: int = 0, offset_y: int = 0) -> None:
        """Wlacza tryb dodawania i klika wybrany obszar na mapie, otwierajac modal."""
        self.click(self.ADD_MODE_BTN)
        self.find_visible(self.ADDING_BANNER)
        map_el = self.find_visible(self.MAP_CONTAINER)
        self.scroll_into_view(map_el)
        (
            ActionChains(self.driver)
            .move_to_element_with_offset(map_el, offset_x, offset_y)
            .click()
            .perform()
        )
        self.wait_for_modal("Nowy punkt mapy")

    def fill_zone_form(
        self,
        name: str,
        zone_type: str = "LOGISTICS",
        latitude: str | None = None,
        longitude: str | None = None,
        description: str = "",
    ) -> None:
        """Wypelnia pola formularza punktu mapy w otwartym modalu."""
        self.type_text(self.ZONE_NAME_INPUT, name)
        self.select_by_value(self.ZONE_TYPE_SELECT, zone_type)
        if latitude is not None:
            self.type_text(self.ZONE_LAT_INPUT, latitude)
        if longitude is not None:
            self.type_text(self.ZONE_LNG_INPUT, longitude)
        self.type_text(self.ZONE_DESC_INPUT, description)

    def submit_zone_form(self) -> None:
        """Wysyla formularz dodawania lub edycji punktu."""
        self.click(self.MODAL_SUBMIT_BTN)

    def create_zone(
        self,
        name: str,
        zone_type: str = "LOGISTICS",
        latitude: str = "53.780000",
        longitude: str = "20.480000",
        description: str = "Punkt utworzony automatycznie.",
        offset_x: int = 0,
        offset_y: int = 0,
    ) -> None:
        """Dodaje nowy punkt na mapie i czeka na wyswietlenie go w panelu szczegolow."""
        self.open_create_zone_modal(offset_x=offset_x, offset_y=offset_y)
        self.fill_zone_form(
            name=name,
            zone_type=zone_type,
            latitude=latitude,
            longitude=longitude,
            description=description,
        )
        self.submit_zone_form()
        self.wait_for_modal_closed()
        self.wait().until(lambda _: self.get_selected_zone_name() == name)

    def get_selected_zone_name(self) -> str:
        """Zwraca nazwe punktu wyswietlanego w panelu szczegolow."""
        return self.find_visible(self.SELECTED_ZONE_TITLE).text.strip()

    def get_selected_zone_panel_text(self) -> str:
        """Zwraca caly tekst z karty szczegolow wybranego punktu."""
        return self.find_visible(self.SELECTED_ZONE_PANEL).text

    def get_markers_count(self) -> int:
        """Zwraca liczbe markerow wyrenderowanych aktualnie na mapie."""
        return len(self.find_all_present(self.MARKERS))

    def edit_selected_zone(self, new_name: str, new_description: str) -> None:
        """Otwiera edycje aktualnie wybranego punktu, zapisuje zmiany i czeka na wynik."""
        self.click(self.EDIT_ZONE_BTN)
        self.wait_for_modal("Edytuj punkt mapy")
        self.type_text(self.ZONE_NAME_INPUT, new_name)
        self.type_text(self.ZONE_DESC_INPUT, new_description)
        self.submit_zone_form()
        self.wait_for_modal_closed()
        self.wait().until(lambda _: self.get_selected_zone_name() == new_name)

    def click_delete_selected_zone(self) -> None:
        """Klika przycisk Usun w panelu szczegolow (wywoluje natywny window.confirm)."""
        self.click(self.DELETE_ZONE_BTN)

    def delete_selected_zone(self, accept: bool) -> str:
        """Klikniecie Usun + obsluga natywnego okna confirm; zwraca tresc alertu."""
        self.click_delete_selected_zone()
        alert = self.wait_for_alert()
        alert_text = alert.text
        if accept:
            alert.accept()
        else:
            alert.dismiss()
        return alert_text
