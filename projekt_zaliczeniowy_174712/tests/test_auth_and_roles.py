"""F1: Testy logowania demonstracyjnego, filtrowania rol oraz kontroli dostepu (RBAC)."""

from __future__ import annotations

import pytest
from selenium.webdriver.remote.webdriver import WebDriver

from data.test_data import (
    COORDINATOR_USER,
    ROLE_FILTER_CASES,
    VOLUNTEER_OLA,
)
from pages.coordinator_nav import CoordinatorNav
from pages.login_page import LoginPage
from pages.volunteer_page import VolunteerPage


@pytest.mark.smoke
@pytest.mark.parametrize(
    ("role_label", "expected_badge", "min_profiles"),
    ROLE_FILTER_CASES,
    ids=["role_coordinator", "role_volunteer", "role_admin", "role_all"],
)
def test_tc01_filter_demo_profiles_by_role(
    driver: WebDriver,
    base_url: str,
    role_label: str,
    expected_badge: str | None,
    min_profiles: int,
) -> None:
    """TC-01: Filtrowanie profili demonstracyjnych wedlug roli na ekranie logowania."""
    login_page = LoginPage(driver, base_url).open_login()

    login_page.select_role_filter(role_label)
    names = login_page.get_visible_profile_names()
    badges = login_page.get_visible_role_badges()

    assert len(names) >= min_profiles
    if expected_badge is not None:
        assert badges
        assert all(badge == expected_badge for badge in badges)


@pytest.mark.smoke
def test_tc02_coordinator_login_and_logout(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-02: Logowanie jako Koordynator, weryfikacja pulpitu desktopowego i wylogowanie."""
    login_page = LoginPage(driver, base_url).open_login()
    login_page.select_role_filter("Koordynator")
    login_page.login_as(COORDINATOR_USER)

    nav = CoordinatorNav(driver, base_url)
    nav.wait_until_loaded()
    assert "Dzień dobry, Koordynatorze" in nav.get_greeting_text()

    nav.logout()
    assert login_page.is_visible(login_page.HEADING)


@pytest.mark.smoke
def test_tc03_volunteer_login_rbac_and_logout(
    driver: WebDriver,
    base_url: str,
) -> None:
    """TC-03: Logowanie jako Wolontariusz i weryfikacja separacji widoku od koordynatora."""
    login_page = LoginPage(driver, base_url).open_login()
    login_page.select_role_filter("Wolontariusz")
    login_page.login_as(VOLUNTEER_OLA)

    volunteer_page = VolunteerPage(driver, base_url)
    volunteer_page.wait_until_loaded()
    assert "Dzień dobry, Wolontariuszu" in volunteer_page.get_greeting_text()
    assert not volunteer_page.has_coordinator_sidebar()

    volunteer_page.logout()
    assert login_page.is_visible(login_page.HEADING)
