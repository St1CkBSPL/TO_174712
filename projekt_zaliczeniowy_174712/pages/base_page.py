"""Bazowa klasa Page Object Model z jawnym oczekiwaniem (WebDriverWait).

Wszystkie obiekty stron dziedzicza po BasePage, dzieki czemu synchronizacja
w calym projekcie opiera sie wylacznie na mechanizmach Selenium WebDriverWait
bez uzywania time.sleep().
"""

from __future__ import annotations

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.common.alert import Alert
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from config.settings import DEFAULT_TIMEOUT, SHORT_TIMEOUT

Locator = tuple[str, str]


class BasePage:
    """Klasa bazowa udostepniajaca stabilne akcje na elementach DOM."""

    MODAL_DIALOG: Locator = (By.CSS_SELECTOR, "div[role='dialog']")
    MODAL_TITLE: Locator = (By.ID, "modal-title")
    MODAL_CLOSE_BTN: Locator = (By.CSS_SELECTOR, "div[role='dialog'] button[aria-label='Zamknij']")
    MODAL_ERROR: Locator = (
        By.XPATH,
        "//div[@role='dialog']//div[contains(@class, 'bg-red-50')]",
    )
    TOAST_STATUS: Locator = (By.CSS_SELECTOR, "div[role='status']")
    ALERT_ERROR: Locator = (By.CSS_SELECTOR, "div[role='alert']")

    def __init__(self, driver: WebDriver, base_url: str) -> None:
        self.driver = driver
        self.base_url = base_url.rstrip("/")

    def wait(self, timeout: float = DEFAULT_TIMEOUT) -> WebDriverWait[WebDriver]:
        """Tworzy obiekt WebDriverWait z ignorowaniem StaleElementReferenceException."""
        return WebDriverWait(
            self.driver,
            timeout=timeout,
            ignored_exceptions=(StaleElementReferenceException,),
        )

    def open(self, path: str = "") -> None:
        """Otwiera wskazana sciezke wzgledem bazowego URL aplikacji."""
        target = f"{self.base_url}/{path.lstrip('/')}" if path else self.base_url
        self.driver.get(target)

    def find_visible(
        self,
        locator: Locator,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> WebElement:
        """Czeka az element bedzie widoczny w DOM i zwraca go."""
        return self.wait(timeout).until(EC.visibility_of_element_located(locator))

    def find_present(
        self,
        locator: Locator,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> WebElement:
        """Czeka az element pojawi sie w DOM i zwraca go."""
        return self.wait(timeout).until(EC.presence_of_element_located(locator))

    def find_clickable(
        self,
        locator: Locator,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> WebElement:
        """Czeka az element bedzie klikalny i zwraca go."""
        return self.wait(timeout).until(EC.element_to_be_clickable(locator))

    def find_all_present(self, locator: Locator) -> list[WebElement]:
        """Zwraca liste wszystkich elementow pasujacych do lokalizatora."""
        return self.driver.find_elements(*locator)

    def is_visible(self, locator: Locator, timeout: float = SHORT_TIMEOUT) -> bool:
        """Sprawdza czy element jest widoczny w zadanym limicie czasu."""
        try:
            self.find_visible(locator, timeout=timeout)
            return True
        except TimeoutException:
            return False

    def wait_until_invisible(
        self,
        locator: Locator,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> bool:
        """Czeka az element zniknie z widoku lub zostanie usuniety z DOM."""
        return bool(self.wait(timeout).until(EC.invisibility_of_element_located(locator)))

    def scroll_into_view(self, element: WebElement) -> None:
        """Przewija widok tak, aby element znalazl sie na srodku okna."""
        self.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
            element,
        )

    def click(self, locator: Locator, timeout: float = DEFAULT_TIMEOUT) -> None:
        """Klika element po upewnieniu sie, ze jest widoczny i klikalny."""

        def _try_click(drv: WebDriver) -> bool:
            element = EC.element_to_be_clickable(locator)(drv)
            if not isinstance(element, WebElement):
                return False
            self.scroll_into_view(element)
            try:
                element.click()
                return True
            except ElementClickInterceptedException:
                return False

        self.wait(timeout).until(_try_click)

    def type_text(
        self,
        locator: Locator,
        text: str,
        clear: bool = True,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        """Wpisuje tekst do pola tekstowego lub numerycznego kontrolowanego przez React."""
        element = self.find_visible(locator, timeout=timeout)
        self.scroll_into_view(element)
        if clear:
            element.click()
            element.send_keys(Keys.CONTROL, "a")
            element.send_keys(Keys.BACKSPACE)
        if text != "":
            element.send_keys(text)

    def set_react_input_value(
        self,
        locator: Locator,
        value: str,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        """Ustawia wartosc pola kontrolowanego przez React (np. type=date/datetime-local).

        Gwarantuje niezaleznosc od ustawien regionalnych systemu operacyjnego.
        """
        element = self.find_visible(locator, timeout=timeout)
        self.scroll_into_view(element)
        self.driver.execute_script(
            """
            const input = arguments[0];
            const val = arguments[1];
            const descriptor = Object.getOwnPropertyDescriptor(
                window.HTMLInputElement.prototype,
                'value'
            );
            descriptor.set.call(input, val);
            input.dispatchEvent(new Event('input', { bubbles: true }));
            input.dispatchEvent(new Event('change', { bubbles: true }));
            """,
            element,
            value,
        )

    def select_by_value(
        self,
        locator: Locator,
        value: str,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        """Wybiera opcje w elemencie <select> na podstawie atrybutu value."""
        element = self.find_visible(locator, timeout=timeout)
        self.scroll_into_view(element)
        Select(element).select_by_value(value)

    def select_by_visible_text(
        self,
        locator: Locator,
        text: str,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> None:
        """Wybiera opcje w elemencie <select> na podstawie widocznej etykiety."""
        element = self.find_visible(locator, timeout=timeout)
        self.scroll_into_view(element)
        Select(element).select_by_visible_text(text)

    def wait_for_modal(
        self,
        title_substring: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> WebElement:
        """Czeka na otwarcie okna modalnego (opcjonalnie z oczekiwanym tytulem)."""
        modal = self.find_visible(self.MODAL_DIALOG, timeout=timeout)
        if title_substring:
            self.wait(timeout).until(
                EC.text_to_be_present_in_element(self.MODAL_TITLE, title_substring)
            )
        return modal

    def wait_for_modal_closed(self, timeout: float = DEFAULT_TIMEOUT) -> None:
        """Czeka na zamkniecie aktywnego okna modalnego."""
        self.wait_until_invisible(self.MODAL_DIALOG, timeout=timeout)

    def close_modal(self) -> None:
        """Zamyka aktywne okno modalne przyciskiem Zamknij."""
        if self.is_visible(self.MODAL_DIALOG, timeout=1):
            self.click(self.MODAL_CLOSE_BTN)
            self.wait_for_modal_closed()

    def get_modal_error_text(self, timeout: float = DEFAULT_TIMEOUT) -> str:
        """Zwraca tresc komunikatu bledu wyswietlonego wewnatrz okna modalnego."""
        return self.find_visible(self.MODAL_ERROR, timeout=timeout).text.strip()

    def wait_for_toast(
        self,
        expected_substring: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
    ) -> str:
        """Czeka na pojawienie sie komunikatu Toast (role=status) i zwraca jego tresc."""
        if expected_substring:
            self.wait(timeout).until(
                EC.text_to_be_present_in_element(self.TOAST_STATUS, expected_substring)
            )
        return self.find_visible(self.TOAST_STATUS, timeout=timeout).text.strip()

    def wait_for_alert(self, timeout: float = DEFAULT_TIMEOUT) -> Alert:
        """Czeka na natywne okno dialogowe przegladarki (alert/confirm)."""
        return self.wait(timeout).until(EC.alert_is_present())

    def get_input_validation_state(self, locator: Locator) -> tuple[bool, str]:
        """Sprawdza natywna walidacje HTML5 pola formularza (validity.valid i komunikat)."""
        element = self.find_visible(locator)
        is_valid = bool(
            self.driver.execute_script("return arguments[0].checkValidity();", element)
        )
        message = str(
            self.driver.execute_script(
                "return arguments[0].validationMessage || '';",
                element,
            )
        )
        return is_valid, message
