"""Self-study exercises (tasks 1-5)."""
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config import INTERNET_URL

START_BUTTON = (By.CSS_SELECTOR, "#start button")
LOADER = (By.ID, "loading")
RESULT_HEADING = (By.CSS_SELECTOR, "#finish h4")

INPUT_FIELD = (By.CSS_SELECTOR, "#input-example input")
INPUT_BUTTON = (By.CSS_SELECTOR, "#input-example button")
INPUT_MESSAGE = (By.CSS_SELECTOR, "#input-example #message")

PROMPT_BUTTON = (By.XPATH, "//button[text()='Click for JS Prompt']")
ALERT_RESULT = (By.ID, "result")

TINYMCE_IFRAME = (By.ID, "mce_0_ifr")
TINYMCE_BODY = (By.ID, "tinymce")

PARAGRAPHS = (By.CLASS_NAME, "jscroll-added")
JSCROLL_LOADING = (By.CLASS_NAME, "jscroll-loading")
PAGE_FOOTER = (By.ID, "page-footer")


class ScrollUntilParagraphsLoaded:
    """Custom wait condition that scrolls to the footer until N paragraphs are loaded."""

    def __init__(self, min_paragraphs):
        self.min_paragraphs = min_paragraphs

    def __call__(self, driver):
        if driver.find_elements(*JSCROLL_LOADING):
            return False
        paragraphs = driver.find_elements(*PARAGRAPHS)
        if len(paragraphs) >= self.min_paragraphs:
            return paragraphs
        footer = driver.find_element(*PAGE_FOOTER)
        ActionChains(driver).scroll_to_element(footer).perform()
        return False


def test_task1_loader_visible_then_invisible(driver):
    """Task 1: /dynamic_loading/1 – #loading appears after Start, then disappears."""
    driver.get(f"{INTERNET_URL}/dynamic_loading/1")
    wait = WebDriverWait(driver, 10)

    driver.find_element(*START_BUTTON).click()
    loader = wait.until(EC.visibility_of_element_located(LOADER))
    assert loader.is_displayed()

    wait.until(EC.invisibility_of_element(loader))
    assert not loader.is_displayed()
    assert driver.find_element(*RESULT_HEADING).text == "Hello World!"


def test_task2_enable_input_and_type_text(driver):
    """Task 2: /dynamic_controls – click Enable, wait until clickable, enter text."""
    driver.get(f"{INTERNET_URL}/dynamic_controls")
    wait = WebDriverWait(driver, 10)

    assert not driver.find_element(*INPUT_FIELD).is_enabled()
    driver.find_element(*INPUT_BUTTON).click()

    field = wait.until(EC.element_to_be_clickable(INPUT_FIELD))
    assert driver.find_element(*INPUT_MESSAGE).text == "It's enabled!"

    field.send_keys("Selenium explicit wait")
    assert field.get_attribute("value") == "Selenium explicit wait"


def test_task3_prompt_cancelled(driver):
    """Task 3: /javascript_alerts – dismiss JS Prompt and verify result."""
    driver.get(f"{INTERNET_URL}/javascript_alerts")
    driver.find_element(*PROMPT_BUTTON).click()

    alert = WebDriverWait(driver, 5).until(EC.alert_is_present())
    alert.dismiss()

    assert driver.find_element(*ALERT_RESULT).text == "You entered: null"


def test_task4_iframe_tinymce_editor(driver):
    """Task 4: /iframe – switch to #mce_0_ifr and read text from #tinymce."""
    driver.get(f"{INTERNET_URL}/iframe")
    wait = WebDriverWait(driver, 10)

    wait.until(EC.frame_to_be_available_and_switch_to_it(TINYMCE_IFRAME))
    editor = wait.until(EC.visibility_of_element_located(TINYMCE_BODY))
    assert editor.text == "Your content goes here."
    driver.switch_to.default_content()


def test_task5_infinite_scroll_condition_class(driver):
    """Task 5 (*): custom __call__ condition scrolls /infinite_scroll until >= 5 paragraphs."""
    driver.get(f"{INTERNET_URL}/infinite_scroll")
    wait = WebDriverWait(driver, 30)

    paragraphs = wait.until(ScrollUntilParagraphsLoaded(5))
    assert len(paragraphs) >= 5
