"""Obiekt nawigacji panelu koordynatora oraz zarzadzania wydarzeniami."""

from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage, Locator


class CoordinatorNav(BasePage):
    """Obsluguje pasek boczny koordynatora, wybor i tworzenie wydarzen oraz wylogowanie."""

    SIDEBAR: Locator = (By.CSS_SELECTOR, "nav[aria-label='Główna nawigacja']")
    GREETING: Locator = (By.XPATH, "//h1[contains(normalize-space(), 'Dzień dobry')]")
    EVENT_SELECT: Locator = (By.CSS_SELECTOR, "select[aria-label='Aktywne wydarzenie']")
    NEW_EVENT_BTN: Locator = (
        By.XPATH,
        "//header//button[contains(normalize-space(), 'Utwórz nowe wydarzenie') "
        "or normalize-space()='Nowe']",
    )
    REFRESH_BTN: Locator = (By.CSS_SELECTOR, "button[aria-label='Odśwież dane']")
    LOGOUT_BTN: Locator = (
        By.XPATH,
        "//aside//button[contains(normalize-space(), 'Zmień użytkownika')]",
    )
    LOADING_INDICATOR: Locator = (
        By.XPATH,
        "//p[contains(normalize-space(), 'Ładowanie panelu')]",
    )

    # Pola modala "Utwórz nowe wydarzenie"
    EVENT_NAME_INPUT: Locator = (By.ID, "event-name")
    EVENT_START_INPUT: Locator = (By.ID, "event-start")
    EVENT_END_INPUT: Locator = (By.ID, "event-end")
    EVENT_LOCATION_INPUT: Locator = (By.ID, "event-location")
    EVENT_DESC_INPUT: Locator = (By.ID, "event-description")
    MODAL_SUBMIT_BTN: Locator = (By.CSS_SELECTOR, "div[role='dialog'] button[type='submit']")

    def __init__(self, driver: WebDriver, base_url: str) -> None:
        super().__init__(driver, base_url)

    def wait_until_loaded(self) -> None:
        """Czeka na zaladowanie panelu koordynatora i zakonczenie ladowania danych."""
        self.find_visible(self.SIDEBAR)
        self.wait_until_invisible(self.LOADING_INDICATOR)
        self.find_visible(self.EVENT_SELECT)

    def get_greeting_text(self) -> str:
        """Zwraca tekst naglowka powitalnego w zakladce Przeglad."""
        return self.find_visible(self.GREETING).text.strip()

    def navigate_to(self, section_label: str) -> None:
        """Przelacza aktywna zakladke w bocznym menu koordynatora."""
        nav_button: Locator = (
            By.XPATH,
            f"//nav[@aria-label='Główna nawigacja']"
            f"//button[contains(normalize-space(), '{section_label}')]",
        )
        self.click(nav_button)

    def get_active_event_name(self) -> str:
        """Zwraca nazwe aktualnie wybranego wydarzenia z listy w naglowku."""
        select_el = self.find_visible(self.EVENT_SELECT)
        return Select(select_el).first_selected_option.text.strip()

    def select_event_by_name(self, event_name: str) -> None:
        """Wybiera wydarzenie po jego nazwie i czeka na przeladowanie danych."""
        self.select_by_visible_text(self.EVENT_SELECT, event_name)
        self.wait().until(lambda _: self.get_active_event_name() == event_name)
        self.wait_until_invisible(self.LOADING_INDICATOR)

    def open_new_event_modal(self) -> None:
        """Otwiera modal tworzenia nowego wydarzenia."""
        self.click(self.NEW_EVENT_BTN)
        self.wait_for_modal("Utwórz nowe wydarzenie")

    def fill_event_form(
        self,
        name: str,
        start_date: str,
        end_date: str,
        location: str,
        description: str = "",
    ) -> None:
        """Wypelnia formularz w modalu nowego wydarzenia (daty w formacie YYYY-MM-DD)."""
        self.type_text(self.EVENT_NAME_INPUT, name)
        self.set_react_input_value(self.EVENT_START_INPUT, start_date)
        self.set_react_input_value(self.EVENT_END_INPUT, end_date)
        self.type_text(self.EVENT_LOCATION_INPUT, location)
        if description:
            self.type_text(self.EVENT_DESC_INPUT, description)

    def submit_event_form(self) -> None:
        """Wysyla formularz utworzenia wydarzenia."""
        self.click(self.MODAL_SUBMIT_BTN)

    def create_event(
        self,
        name: str,
        start_date: str,
        end_date: str,
        location: str,
        description: str = "Wydarzenie utworzone w tescie automatycznym.",
    ) -> None:
        """Tworzy nowe wydarzenie i czeka na jego ustawienie jako aktywnego."""
        self.open_new_event_modal()
        self.fill_event_form(
            name=name,
            start_date=start_date,
            end_date=end_date,
            location=location,
            description=description,
        )
        self.submit_event_form()
        self.wait_for_modal_closed()
        self.wait().until(lambda _: self.get_active_event_name() == name)
        self.wait_until_invisible(self.LOADING_INDICATOR)

    def refresh(self) -> None:
        """Odswieza dane aktywnego wydarzenia."""
        self.click(self.REFRESH_BTN)

    def logout(self) -> None:
        """Wylogowuje koordynatora i wraca do ekranu wyboru profilu."""
        self.click(self.LOGOUT_BTN)
        self.find_visible((By.XPATH, "//h2[normalize-space()='Wybierz profil']"))
