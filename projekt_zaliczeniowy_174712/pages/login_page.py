"""Obiekt strony ekranu logowania demonstracyjnego (wybor profilu i filtrowanie rol)."""

from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage, Locator


class LoginPage(BasePage):
    """Reprezentuje ekran wyboru uzytkownika EventFlow (LoginScreen)."""

    HEADING: Locator = (By.XPATH, "//h2[normalize-space()='Wybierz profil']")
    PROFILE_NAMES: Locator = (
        By.XPATH,
        "//div[contains(@class, 'grid')]//button[.//span[contains(@class, 'font-black')]]"
        "//span[contains(@class, 'font-black')]",
    )
    PROFILE_ROLE_BADGES: Locator = (
        By.XPATH,
        "//div[contains(@class, 'grid')]//button[.//span[contains(@class, 'font-black')]]"
        "//span[contains(@class, 'rounded-full')]",
    )

    def __init__(self, driver: WebDriver, base_url: str) -> None:
        super().__init__(driver, base_url)

    def open_login(self) -> LoginPage:
        """Otwiera ekran logowania i czeka na zaladowanie profili uzytkownikow."""
        self.open()
        self.wait_until_loaded()
        return self

    def wait_until_loaded(self) -> None:
        """Czeka na naglowek ekranu logowania oraz widocznosc co najmniej jednego profilu."""
        self.find_visible(self.HEADING)
        self.wait().until(lambda d: len(d.find_elements(*self.PROFILE_NAMES)) > 0)

    def select_role_filter(self, role_label: str) -> None:
        """Klika przycisk filtra roli (np. 'Wszyscy', 'Koordynator', 'Wolontariusz')."""
        locator: Locator = (
            By.XPATH,
            f"//button[@type='button' and normalize-space()='{role_label}']",
        )
        self.click(locator)

    def get_visible_profile_names(self) -> list[str]:
        """Zwraca liste nazw wszystkich widocznych profili uzytkownikow."""
        return [
            el.text.strip()
            for el in self.find_all_present(self.PROFILE_NAMES)
            if el.is_displayed() and el.text.strip()
        ]

    def get_visible_role_badges(self) -> list[str]:
        """Zwraca liste etykiet rol przypisanych do widocznych kart profili."""
        return [
            el.text.strip()
            for el in self.find_all_present(self.PROFILE_ROLE_BADGES)
            if el.is_displayed() and el.text.strip()
        ]

    def login_as(self, full_name: str) -> None:
        """Loguje uzytkownika o wskazanej nazwie i czeka na przejscie do panelu."""
        profile_button: Locator = (
            By.XPATH,
            f"//button[@type='button' and .//span[normalize-space()='{full_name}']]",
        )
        self.click(profile_button)
        self.wait_until_invisible(self.HEADING)
