"""Obiekt strony widoku magazynu, katalogu zasobow i transferow sprzetu."""

from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from pages.base_page import BasePage, Locator


class WarehousePage(BasePage):
    """Reprezentuje widok 'Magazyn i wyposażenie' w panelu koordynatora."""

    HEADING: Locator = (By.XPATH, "//h1[normalize-space()='Magazyn i wyposażenie']")
    NEW_TRANSFER_BTN: Locator = (
        By.XPATH,
        "//button[contains(normalize-space(), 'Nowy transfer')]",
    )
    ADD_EQUIPMENT_BTN: Locator = (
        By.XPATH,
        "//button[contains(normalize-space(), 'Dodaj zasób')]",
    )

    # Filtry katalogu zasobow
    CATALOG_SECTION: str = "//section[.//h2[normalize-space()='Katalog zasobów']]"
    CATALOG_SEARCH_INPUT: Locator = (By.CSS_SELECTOR, "input[aria-label='Szukaj w katalogu']")
    CATALOG_CATEGORY_SELECT: Locator = (By.CSS_SELECTOR, "select[aria-label='Kategoria katalogu']")
    CATALOG_STATUS_SELECT: Locator = (By.CSS_SELECTOR, "select[aria-label='Status katalogu']")
    CATALOG_EMPTY_STATE: Locator = (
        By.XPATH,
        "//section[.//h2[normalize-space()='Katalog zasobów']]"
        "//p[normalize-space()='Brak zasobów']",
    )

    # Pola modala dodawania / edycji zasobu
    EQ_NAME_INPUT: Locator = (By.ID, "equipment-name")
    EQ_CATEGORY_SELECT: Locator = (By.ID, "equipment-category")
    EQ_UNIT_INPUT: Locator = (By.ID, "equipment-unit")
    EQ_STATUS_SELECT: Locator = (By.ID, "equipment-status")
    EQ_TOTAL_INPUT: Locator = (By.ID, "equipment-total")
    EQ_AVAILABLE_INPUT: Locator = (By.ID, "equipment-available")
    EQ_DESC_INPUT: Locator = (By.ID, "equipment-description")

    # Pola modala transferu magazynowego
    TRANSFER_EQUIPMENT_SELECT: Locator = (By.ID, "transfer-equipment")
    TRANSFER_SOURCE_SELECT: Locator = (By.ID, "source-zone")
    TRANSFER_TARGET_SELECT: Locator = (By.ID, "target-zone")
    TRANSFER_QTY_INPUT: Locator = (By.ID, "transfer-quantity")
    TRANSFER_STATUS_SELECT: Locator = (By.ID, "transfer-status")
    MODAL_SUBMIT_BTN: Locator = (By.CSS_SELECTOR, "div[role='dialog'] button[type='submit']")

    # Sekcja stanow magazynowych w punktach
    INVENTORY_SECTION: str = "//section[.//input[@aria-label='Szukaj sprzętu']]"
    INVENTORY_SEARCH_INPUT: Locator = (By.CSS_SELECTOR, "input[aria-label='Szukaj sprzętu']")

    def __init__(self, driver: WebDriver, base_url: str) -> None:
        super().__init__(driver, base_url)

    def wait_until_loaded(self) -> None:
        """Czeka na zaladowanie widoku magazynu."""
        self.find_visible(self.HEADING)

    # --- Katalog zasobow ---

    def open_add_equipment_modal(self) -> None:
        """Otwiera modal tworzenia nowego zasobu w katalogu."""
        self.click(self.ADD_EQUIPMENT_BTN)
        self.wait_for_modal("Nowy zasób")

    def open_edit_equipment_modal(self, equipment_name: str) -> None:
        """Otwiera modal edycji istniejacego zasobu z tabeli katalogu."""
        edit_btn: Locator = (
            By.XPATH,
            f"{self.CATALOG_SECTION}//tr[.//p[normalize-space()='{equipment_name}']]"
            "//button[contains(normalize-space(), 'Edytuj')]",
        )
        self.click(edit_btn)
        self.wait_for_modal("Edytuj zasób")

    def fill_equipment_form(
        self,
        name: str,
        category: str = "SAFETY",
        unit: str = "szt.",
        status: str = "IN_WAREHOUSE",
        total_quantity: int = 10,
        available_quantity: int = 10,
        description: str = "",
    ) -> None:
        """Wypelnia pola formularza w modalu dodawania/edycji zasobu."""
        self.type_text(self.EQ_NAME_INPUT, name)
        self.select_by_value(self.EQ_CATEGORY_SELECT, category)
        self.type_text(self.EQ_UNIT_INPUT, unit)
        self.select_by_value(self.EQ_STATUS_SELECT, status)
        self.type_text(self.EQ_TOTAL_INPUT, str(total_quantity))
        self.type_text(self.EQ_AVAILABLE_INPUT, str(available_quantity))
        if description:
            self.type_text(self.EQ_DESC_INPUT, description)

    def submit_modal_form(self) -> None:
        """Wysyla formularz aktualnie otwartego modala."""
        self.click(self.MODAL_SUBMIT_BTN)

    def create_equipment(
        self,
        name: str,
        category: str = "SAFETY",
        unit: str = "szt.",
        status: str = "IN_WAREHOUSE",
        total_quantity: int = 10,
        available_quantity: int = 10,
        description: str = "Zasob utworzony w tescie automatycznym.",
    ) -> None:
        """Dodaje zasob do katalogu i czeka na pojawienie sie go w tabeli."""
        self.open_add_equipment_modal()
        self.fill_equipment_form(
            name=name,
            category=category,
            unit=unit,
            status=status,
            total_quantity=total_quantity,
            available_quantity=available_quantity,
            description=description,
        )
        self.submit_modal_form()
        self.wait_for_modal_closed()
        self.wait().until(lambda _: self.has_catalog_item(name))

    def has_catalog_item(self, equipment_name: str) -> bool:
        """Sprawdza czy zasob o wskazanej nazwie jest widoczny w katalogu."""
        locator: Locator = (
            By.XPATH,
            f"{self.CATALOG_SECTION}//tbody//tr[.//p[normalize-space()='{equipment_name}']]",
        )
        return self.is_visible(locator)

    def get_catalog_item_stock_text(self, equipment_name: str) -> str:
        """Zwraca etykiete 'dostepne / razem' dla wskazanego zasobu w katalogu."""
        locator: Locator = (
            By.XPATH,
            f"{self.CATALOG_SECTION}//tbody//tr[.//p[normalize-space()='{equipment_name}']]"
            "//td[4]//span[contains(@class, 'rounded-full')]",
        )
        return self.find_visible(locator).text.strip()

    def click_decrease_stock(self, equipment_name: str) -> None:
        """Klika przycisk '-' zmniejszajacy dostepny stan wybranego zasobu."""
        btn: Locator = (
            By.CSS_SELECTOR,
            f"button[aria-label='Zmniejsz dostępny stan {equipment_name}']",
        )
        self.click(btn)

    def click_increase_stock(self, equipment_name: str) -> None:
        """Klika przycisk '+' zwiekszajacy dostepny stan wybranego zasobu."""
        btn: Locator = (
            By.CSS_SELECTOR,
            f"button[aria-label='Zwiększ dostępny stan {equipment_name}']",
        )
        self.click(btn)

    def is_increase_stock_enabled(self, equipment_name: str) -> bool:
        """Sprawdza czy przycisk '+' dla zasobu jest aktywny."""
        btn: Locator = (
            By.CSS_SELECTOR,
            f"button[aria-label='Zwiększ dostępny stan {equipment_name}']",
        )
        return self.find_visible(btn).is_enabled()

    def filter_catalog(
        self,
        search: str | None = None,
        category: str | None = None,
        status: str | None = None,
    ) -> None:
        """Ustawia filtry wyszukiwania w tabeli katalogu zasobow."""
        if search is not None:
            self.type_text(self.CATALOG_SEARCH_INPUT, search)
        if category is not None:
            self.select_by_value(self.CATALOG_CATEGORY_SELECT, category)
        if status is not None:
            self.select_by_value(self.CATALOG_STATUS_SELECT, status)

    def get_visible_catalog_names(self) -> list[str]:
        """Zwraca nazwy wszystkich aktualnie widocznych zasobow w tabeli katalogu."""
        locator: Locator = (By.XPATH, f"{self.CATALOG_SECTION}//tbody//tr/td[1]/p[1]")
        return [
            el.text.strip()
            for el in self.find_all_present(locator)
            if el.is_displayed() and el.text.strip()
        ]

    def is_catalog_empty_visible(self) -> bool:
        """Sprawdza czy wyswietlany jest pusty stan katalogu ('Brak zasobów')."""
        return self.is_visible(self.CATALOG_EMPTY_STATE)

    # --- Transfery magazynowe ---

    def open_transfer_modal(self) -> None:
        """Otwiera modal transferu magazynowego."""
        self.click(self.NEW_TRANSFER_BTN)
        self.wait_for_modal("Transfer magazynowy")

    def fill_transfer_form(
        self,
        equipment_name: str,
        source_zone_name: str,
        target_zone_name: str,
        quantity: int,
        status: str = "DEPLOYED",
    ) -> None:
        """Wypelnia pola formularza transferu magazynowego."""
        self.select_by_visible_text(self.TRANSFER_EQUIPMENT_SELECT, equipment_name)
        self.select_by_visible_text(self.TRANSFER_SOURCE_SELECT, source_zone_name)
        self.select_by_visible_text(self.TRANSFER_TARGET_SELECT, target_zone_name)
        self.type_text(self.TRANSFER_QTY_INPUT, str(quantity))
        self.select_by_value(self.TRANSFER_STATUS_SELECT, status)

    def perform_transfer(
        self,
        equipment_name: str,
        source_zone_name: str,
        target_zone_name: str,
        quantity: int,
        status: str = "DEPLOYED",
    ) -> str:
        """Wykonuje poprawny transfer sprzetu i zwraca komunikat Toast."""
        self.open_transfer_modal()
        self.fill_transfer_form(
            equipment_name=equipment_name,
            source_zone_name=source_zone_name,
            target_zone_name=target_zone_name,
            quantity=quantity,
            status=status,
        )
        self.submit_modal_form()
        self.wait_for_modal_closed()
        return self.wait_for_toast("Transfer sprzętu został zapisany")

    def get_inventory_quantity(self, equipment_name: str, zone_name: str) -> int:
        """Odczytuje biezaca liczbe sztuk wskazanego sprzetu w wybranym punkcie."""
        locator: Locator = (
            By.XPATH,
            f"{self.INVENTORY_SECTION}//tbody//tr"
            f"[td[1][normalize-space()='{equipment_name}'] "
            f"and td[2][normalize-space()='{zone_name}']]/td[4]",
        )
        text = self.find_visible(locator).text.strip()
        return int(text)
