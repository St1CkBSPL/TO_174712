"""Obiekt strony panelu mobilnego/webowego wolontariusza."""

from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage, Locator


class VolunteerPage(BasePage):
    """Reprezentuje panel wolontariusza (Start, Mapa, Zadania, Zglos incydent)."""

    GREETING: Locator = (
        By.XPATH,
        "//h1[contains(normalize-space(), 'Dzień dobry, Wolontariuszu')]",
    )
    LOGOUT_BTN: Locator = (By.CSS_SELECTOR, "button[aria-label='Zmień użytkownika']")
    REFRESH_BTN: Locator = (By.CSS_SELECTOR, "button[aria-label='Odśwież']")
    COORDINATOR_SIDEBAR: Locator = (
        By.CSS_SELECTOR,
        "nav[aria-label='Główna nawigacja']",
    )

    # Formularz zgloszenia incydentu
    INCIDENT_HEADING: Locator = (By.XPATH, "//h1[normalize-space()='Zgłoś incydent']")
    ZONE_SELECT: Locator = (By.ID, "volunteer-zone")
    CATEGORY_SELECT: Locator = (By.ID, "volunteer-category")
    TITLE_INPUT: Locator = (By.ID, "volunteer-title")
    DESCRIPTION_INPUT: Locator = (By.ID, "volunteer-description")
    SUBMIT_INCIDENT_BTN: Locator = (By.CSS_SELECTOR, "form button[type='submit']")

    # Widok zadan wolontariusza
    TASKS_HEADING: Locator = (By.XPATH, "//h1[normalize-space()='Zadania']")

    def __init__(self, driver: WebDriver, base_url: str) -> None:
        super().__init__(driver, base_url)

    def wait_until_loaded(self) -> None:
        """Czeka na zaladowanie widoku startowego wolontariusza."""
        self.find_visible(self.GREETING)

    def get_greeting_text(self) -> str:
        """Zwraca tekst powitania wolontariusza."""
        return self.find_visible(self.GREETING).text.strip()

    def has_coordinator_sidebar(self) -> bool:
        """Weryfikuje czy wolontariusz NIE widzi bocznej nawigacji koordynatora."""
        return len(self.find_all_present(self.COORDINATOR_SIDEBAR)) > 0

    def navigate_to(self, tab_label: str) -> None:
        """Przelacza zakladke w pasku nawigacji wolontariusza ('Start', 'Mapa', 'Zadania', 'Zgłoś')."""
        tab_btn: Locator = (
            By.XPATH,
            f"//header//nav//button[contains(normalize-space(), '{tab_label}')]",
        )
        self.click(tab_btn)

    def submit_incident(
        self,
        zone_name: str,
        severity_label: str,
        category_value: str,
        title: str,
        description: str,
    ) -> str:
        """Wypelnia i wysyla formularz zgloszenia incydentu; zwraca tresc komunikatu Toast."""
        self.navigate_to("Zgłoś")
        self.find_visible(self.INCIDENT_HEADING)
        self.select_by_visible_text(self.ZONE_SELECT, zone_name)
        severity_btn: Locator = (
            By.XPATH,
            f"//form//button[@type='button' and normalize-space()='{severity_label}']",
        )
        self.click(severity_btn)
        self.select_by_value(self.CATEGORY_SELECT, category_value)
        self.type_text(self.TITLE_INPUT, title)
        self.type_text(self.DESCRIPTION_INPUT, description)
        self.click(self.SUBMIT_INCIDENT_BTN)
        return self.wait_for_toast("Zgłoszenie dotarło do koordynatora")

    def open_tasks(self) -> None:
        """Przechodzi do zakladki zadan wolontariusza."""
        self.navigate_to("Zadania")
        self.find_visible(self.TASKS_HEADING)

    def filter_tasks(self, filter_label: str) -> None:
        """Wybiera filtr statusu zadan ('Wszystkie', 'Do zrobienia', 'W trakcie', 'Ukończone')."""
        btn: Locator = (
            By.XPATH,
            f"//button[@type='button' and normalize-space()='{filter_label}']",
        )
        self.click(btn)

    def has_task(self, title: str) -> bool:
        """Sprawdza czy na liscie zadan widoczne jest zadanie o podanym tytule."""
        locator: Locator = (By.XPATH, f"//section[.//h2[normalize-space()='{title}']]")
        return self.is_visible(locator)

    def claim_task(self, title: str) -> str:
        """Podejmuje otwarte zadanie i zwraca komunikat Toast."""
        btn: Locator = (
            By.XPATH,
            f"//section[.//h2[normalize-space()='{title}']]//button[normalize-space()='Podejmij']",
        )
        self.click(btn)
        return self.wait_for_toast("Zadanie przypisano do Ciebie")

    def complete_task(self, title: str) -> str:
        """Oznacza przypisane zadanie jako ukonczone i zwraca komunikat Toast."""
        btn: Locator = (
            By.XPATH,
            f"//section[.//h2[normalize-space()='{title}']]"
            "//button[normalize-space()='Oznacz jako ukończone']",
        )
        self.click(btn)
        return self.wait_for_toast("Zadanie ukończone")

    def refresh(self) -> None:
        """Odswieza dane w panelu wolontariusza przyciskiem Odswiez."""
        self.click(self.REFRESH_BTN)
        self.wait().until(lambda _: self.find_visible(self.REFRESH_BTN).is_enabled())

    def logout(self) -> None:
        """Wylogowuje wolontariusza i wraca na ekran logowania."""
        self.click(self.LOGOUT_BTN)
        self.find_visible((By.XPATH, "//h2[normalize-space()='Wybierz profil']"))
