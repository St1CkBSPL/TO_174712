"""Elements changed asynchronously: /dynamic_controls."""
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import INTERNET_URL

CHECKBOX = (By.ID, "checkbox")
CHECKBOX_BUTTON = (By.CSS_SELECTOR, "#checkbox-example button")
MESSAGE = (By.ID, "message")


def test_remove_and_add_checkbox(driver):
    driver.get(f"{INTERNET_URL}/dynamic_controls")
    wait = WebDriverWait(driver, 10)
    checkbox = driver.find_element(*CHECKBOX)
    driver.find_element(*CHECKBOX_BUTTON).click()       # Remove
    wait.until(EC.staleness_of(checkbox))               # gone from the DOM
    assert driver.find_element(*MESSAGE).text == "It's gone!"
    driver.find_element(*CHECKBOX_BUTTON).click()       # Add
    wait.until(EC.visibility_of_element_located(CHECKBOX))
    assert driver.find_element(*MESSAGE).text == "It's back!"
