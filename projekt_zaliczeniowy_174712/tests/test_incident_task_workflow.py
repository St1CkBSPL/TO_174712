"""F5: Testy przeplywu E2E miedzy Wolontariuszem a Koordynatorem (incydent -> zadanie)."""

from __future__ import annotations

import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from data.test_data import (
    COORDINATOR_USER,
    DEFAULT_EVENT_NAME,
    SEEDED_ZONE_START,
    VOLUNTEER_OLA,
    VOLUNTEER_PIOTR,
    unique_label,
)
from pages.coordinator_nav import CoordinatorNav
from pages.login_page import LoginPage
from pages.tasks_incidents_page import IncidentsPage, TasksPage
from pages.volunteer_page import VolunteerPage


@pytest.mark.e2e
def test_tc17_volunteer_incident_generates_urgent_task_for_coordinator(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-17: Pilny incydent zgloszony przez wolontariusza tworzy pilne zadanie u koordynatora."""
    incident_title = unique_label("Brak wody na starcie")
    incident_desc = "Skonczyly sie zgrzewki wody na stanowisku startowym — pilna dostawa."

    # 1. Wolontariusz zglasza incydent o priorytecie Wysoki
    login_page = LoginPage(driver, base_url).open_login()
    login_page.select_role_filter("Wolontariusz")
    login_page.login_as(VOLUNTEER_OLA)

    volunteer_page = VolunteerPage(driver, base_url)
    volunteer_page.wait_until_loaded()
    toast = volunteer_page.submit_incident(
        zone_name=SEEDED_ZONE_START,
        severity_label="Wysoki",
        category_value="EQUIPMENT_SHORTAGE",
        title=incident_title,
        description=incident_desc,
    )
    assert "Zgłoszenie dotarło do koordynatora" in toast
    volunteer_page.logout()

    # 2. Koordynator weryfikuje pojawienie sie incydentu oraz wygenerowanego zadania
    login_page.wait_until_loaded()
    login_page.select_role_filter("Koordynator")
    login_page.login_as(COORDINATOR_USER)

    nav = CoordinatorNav(driver, base_url)
    nav.wait_until_loaded()
    if nav.get_active_event_name() != DEFAULT_EVENT_NAME:
        nav.select_event_by_name(DEFAULT_EVENT_NAME)

    nav.navigate_to("Incydenty")
    incidents_page = IncidentsPage(driver, base_url)
    incidents_page.wait_until_loaded()
    assert incidents_page.has_incident(incident_title)
    badges = incidents_page.get_incident_badges(incident_title)
    assert "Wysoki" in badges
    assert "Brak sprzętu" in badges

    nav.navigate_to("Zadania")
    tasks_page = TasksPage(driver, base_url)
    tasks_page.wait_until_loaded()
    tasks_page.filter_by_status("TODO")
    tasks_page.filter_by_priority("HIGH")
    tasks_page.set_urgent_only(True)

    assert tasks_page.has_task(incident_title)


@pytest.mark.e2e
def test_tc18_volunteer_claims_and_completes_task_resolving_incident(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-18: Podjecie i ukonczenie zadania przez wolontariusza aktualizuje status u koordynatora."""
    incident_title = unique_label("Uszkodzona barierka")
    incident_desc = "Barierka przy linii mety przewrocila sie i wymaga natychmiastowej poprawy."

    # 1. Wolontariusz zglasza incydent
    login_page = LoginPage(driver, base_url).open_login()
    login_page.select_role_filter("Wolontariusz")
    login_page.login_as(VOLUNTEER_PIOTR)

    volunteer_page = VolunteerPage(driver, base_url)
    volunteer_page.wait_until_loaded()
    volunteer_page.submit_incident(
        zone_name=SEEDED_ZONE_START,
        severity_label="Krytyczny",
        category_value="SAFETY",
        title=incident_title,
        description=incident_desc,
    )

    # Obejscie wykrytego defektu BUG-01: formularz incydentu nie odswieza automatycznie zadan
    volunteer_page.refresh()

    # 2. Wolontariusz przechodzi do Zadan, podejmuje i konczy zadanie
    volunteer_page.open_tasks()
    volunteer_page.filter_tasks("Do zrobienia")
    assert volunteer_page.has_task(incident_title)

    claim_toast = volunteer_page.claim_task(incident_title)
    assert "Zadanie przypisano do Ciebie" in claim_toast

    volunteer_page.filter_tasks("W trakcie")
    assert volunteer_page.has_task(incident_title)

    complete_toast = volunteer_page.complete_task(incident_title)
    assert "Zadanie ukończone" in complete_toast

    volunteer_page.filter_tasks("Ukończone")
    assert volunteer_page.has_task(incident_title)
    volunteer_page.logout()

    # 3. Koordynator potwierdza, ze zadanie widnieje w filtrze "Ukończone"
    login_page.wait_until_loaded()
    login_page.select_role_filter("Koordynator")
    login_page.login_as(COORDINATOR_USER)

    nav = CoordinatorNav(driver, base_url)
    nav.wait_until_loaded()
    if nav.get_active_event_name() != DEFAULT_EVENT_NAME:
        nav.select_event_by_name(DEFAULT_EVENT_NAME)

    nav.navigate_to("Zadania")
    tasks_page = TasksPage(driver, base_url)
    tasks_page.wait_until_loaded()
    tasks_page.filter_by_status("DONE")
    assert tasks_page.has_task(incident_title)
