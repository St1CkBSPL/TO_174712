"""Obiekty stron widokow 'Zadania' oraz 'Incydenty' w panelu koordynatora."""

from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage, Locator


class TasksPage(BasePage):
    """Reprezentuje widok 'Zadania' koordynatora wraz z filtrami operacyjnymi."""

    HEADING: Locator = (By.XPATH, "//h1[normalize-space()='Zadania']")
    STATUS_FILTER: Locator = (By.CSS_SELECTOR, "select[aria-label='Status zadania']")
    VOLUNTEER_FILTER: Locator = (By.CSS_SELECTOR, "select[aria-label='Wolontariusz']")
    ZONE_FILTER: Locator = (By.CSS_SELECTOR, "select[aria-label='Punkt']")
    PRIORITY_FILTER: Locator = (By.CSS_SELECTOR, "select[aria-label='Priorytet']")
    URGENT_CHECKBOX: Locator = (
        By.XPATH,
        "//label[contains(normalize-space(), 'Tylko pilne')]//input[@type='checkbox']",
    )

    def __init__(self, driver: WebDriver, base_url: str) -> None:
        super().__init__(driver, base_url)

    def wait_until_loaded(self) -> None:
        """Czeka na wyswietlenie widoku zadan."""
        self.find_visible(self.HEADING)

    def filter_by_status(self, status_value: str) -> None:
        """Filtruje zadania po statusie ('ALL', 'TODO', 'IN_PROGRESS', 'DONE', 'CANCELLED')."""
        self.select_by_value(self.STATUS_FILTER, status_value)

    def filter_by_priority(self, priority_value: str) -> None:
        """Filtruje zadania po priorytecie ('ALL', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL')."""
        self.select_by_value(self.PRIORITY_FILTER, priority_value)

    def set_urgent_only(self, checked: bool) -> None:
        """Ustawia stan checkboxa 'Tylko pilne'."""
        checkbox = self.find_visible(self.URGENT_CHECKBOX)
        if checkbox.is_selected() != checked:
            self.click(self.URGENT_CHECKBOX)

    def has_task(self, title: str) -> bool:
        """Sprawdza czy na liscie widoczna jest karta zadania o wskazanym tytule."""
        locator: Locator = (By.XPATH, f"//section[.//h2[normalize-space()='{title}']]")
        return self.is_visible(locator)

    def get_task_card_text(self, title: str) -> str:
        """Zwraca caly tekst karty zadania o wskazanym tytule."""
        locator: Locator = (By.XPATH, f"//section[.//h2[normalize-space()='{title}']]")
        return self.find_visible(locator).text


class IncidentsPage(BasePage):
    """Reprezentuje widok 'Incydenty' koordynatora."""

    HEADING: Locator = (By.XPATH, "//h1[normalize-space()='Incydenty']")

    def __init__(self, driver: WebDriver, base_url: str) -> None:
        super().__init__(driver, base_url)

    def wait_until_loaded(self) -> None:
        """Czeka na zaladowanie listy incydentow."""
        self.find_visible(self.HEADING)

    def has_incident(self, title: str) -> bool:
        """Sprawdza czy incydent o wskazanym tytule widnieje na liscie zgloszen."""
        locator: Locator = (By.XPATH, f"//article[.//h3[normalize-space()='{title}']]")
        return self.is_visible(locator)

    def get_incident_badges(self, title: str) -> list[str]:
        """Zwraca liste etykiet (badge) przypisanych do wybranego incydentu."""
        locator: Locator = (
            By.XPATH,
            f"//article[.//h3[normalize-space()='{title}']]"
            "//span[contains(@class, 'rounded-full')]",
        )
        return [
            el.text.strip()
            for el in self.find_all_present(locator)
            if el.is_displayed() and el.text.strip()
        ]
