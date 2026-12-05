"""Obiekt strony widoku harmonogramu zmian koordynatora."""

from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage, Locator


class SchedulePage(BasePage):
    """Reprezentuje widok 'Harmonogram zmian' oraz modal dodawania zmiany."""

    HEADING: Locator = (By.XPATH, "//h1[normalize-space()='Harmonogram zmian']")
    CREATE_SHIFT_BTN: Locator = (
        By.XPATH,
        "//button[contains(normalize-space(), 'Utwórz zmianę')]",
    )

    # Pola modala "Nowa zmiana"
    SHIFT_TITLE_INPUT: Locator = (By.ID, "shift-title")
    SHIFT_ROLE_INPUT: Locator = (By.ID, "shift-role")
    SHIFT_ZONE_SELECT: Locator = (By.ID, "shift-zone")
    SHIFT_VOLUNTEER_SELECT: Locator = (By.ID, "shift-volunteer")
    SHIFT_START_INPUT: Locator = (By.ID, "shift-start")
    SHIFT_END_INPUT: Locator = (By.ID, "shift-end")
    MODAL_SUBMIT_BTN: Locator = (By.CSS_SELECTOR, "div[role='dialog'] button[type='submit']")

    def __init__(self, driver: WebDriver, base_url: str) -> None:
        super().__init__(driver, base_url)

    def wait_until_loaded(self) -> None:
        """Czeka na zaladowanie widoku harmonogramu zmian."""
        self.find_visible(self.HEADING)

    def open_create_shift_modal(self) -> None:
        """Otwiera okno modalne tworzenia nowej zmiany."""
        self.click(self.CREATE_SHIFT_BTN)
        self.wait_for_modal("Nowa zmiana")

    def fill_shift_form(
        self,
        title: str,
        role_name: str,
        zone_name: str,
        start_time: str,
        end_time: str,
        volunteer_name: str | None = None,
    ) -> None:
        """Wypelnia formularz nowej zmiany (czasy w formacie YYYY-MM-DDTHH:MM)."""
        self.type_text(self.SHIFT_TITLE_INPUT, title)
        self.type_text(self.SHIFT_ROLE_INPUT, role_name)
        self.select_by_visible_text(self.SHIFT_ZONE_SELECT, zone_name)
        if volunteer_name is None:
            self.select_by_value(self.SHIFT_VOLUNTEER_SELECT, "")
        else:
            self.select_by_visible_text(self.SHIFT_VOLUNTEER_SELECT, volunteer_name)
        self.set_react_input_value(self.SHIFT_START_INPUT, start_time)
        self.set_react_input_value(self.SHIFT_END_INPUT, end_time)

    def submit_shift_form(self) -> None:
        """Wysyla formularz nowej zmiany."""
        self.click(self.MODAL_SUBMIT_BTN)

    def create_shift(
        self,
        title: str,
        role_name: str,
        zone_name: str,
        start_time: str,
        end_time: str,
        volunteer_name: str | None = None,
    ) -> str:
        """Tworzy zmiane, czeka na zamkniecie modala i zwraca komunikat Toast."""
        self.open_create_shift_modal()
        self.fill_shift_form(
            title=title,
            role_name=role_name,
            zone_name=zone_name,
            start_time=start_time,
            end_time=end_time,
            volunteer_name=volunteer_name,
        )
        self.submit_shift_form()
        self.wait_for_modal_closed()
        return self.wait_for_toast("Zmiana została dodana")

    def has_shift(self, title: str) -> bool:
        """Sprawdza czy zmiana o podanym tytule widnieje na liscie harmonogramu."""
        locator: Locator = (By.XPATH, f"//p[normalize-space()='{title}']")
        return self.is_visible(locator)

    def get_shift_status_badge(self, title: str) -> str:
        """Zwraca status zmiany ('Obsadzona' lub 'Otwarta') dla wiersza o zadanym tytule."""
        locator: Locator = (
            By.XPATH,
            f"//div[contains(@class, 'grid') and .//p[normalize-space()='{title}']]"
            "//span[contains(@class, 'rounded-full')]",
        )
        return self.find_visible(locator).text.strip()
