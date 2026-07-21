"""SiliconExpert authentication."""

import logging
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

from constants import SE_BASE_URL, LOGIN_TIMEOUT
from logger import log

# UI Selectors scoped cleanly at the module level
EMAIL_INPUT = (By.ID, "input_email_sd")
PASSWORD_INPUT = (By.ID, "pwd")
SUBMIT_BUTTON = (By.ID, "submitBTN")
SEARCHBOX_INPUT = (By.ID, "input-searchbox")
GLOBAL_ERROR_BANNER = (By.ID, "Login_errow")
LOGOUT_LINK = (By.XPATH, "//span[@class='k-link k-menu-link last-item']")


class AuthenticationError(RuntimeError):
    """Raised when the automation framework fails to authenticate cleanly."""
    pass


def login(driver: webdriver.Chrome, email: str, password: str) -> None:
    """Log in to SiliconExpert. Raises AuthenticationError on failure."""
    log.info("Navigating to SiliconExpert login …")
    driver.get(SE_BASE_URL)

    wait = WebDriverWait(driver, LOGIN_TIMEOUT)

    try:
        # Step 1: Interact with login fields safely
        email_field = wait.until(EC.visibility_of_element_located(EMAIL_INPUT))
        email_field.clear()
        email_field.send_keys(email)

        password_field = driver.find_element(*PASSWORD_INPUT)
        password_field.clear()
        password_field.send_keys(password)

        submit_btn = driver.find_element(*SUBMIT_BUTTON)
        submit_btn.click()
        log.debug("Credentials submitted. Validating session state...")

    except (TimeoutException, WebDriverException) as exc:
        log.error("Failed to interact with the login form fields.")
        raise AuthenticationError("Login form UI elements were inaccessible.") from exc

    # Step 2: Validate successful landing state
    try:
        wait.until(EC.visibility_of_element_located(SEARCHBOX_INPUT))
        log.info("Login successful.")
        
    except TimeoutException as exc:
        _handle_login_failure(driver, exc)


def _handle_login_failure(driver: webdriver.Chrome, original_exc: TimeoutException) -> None:
    """Internal diagnostic helper to scrape error state, log details, and raise."""
    current_url = driver.current_url
    page_text_summary = "Unknown reason"
    
    # Try to extract explicit application error messages from the UI
    try:
        error_element = driver.find_element(*GLOBAL_ERROR_BANNER)
        if error_element.is_displayed():
            page_text_summary = error_element.text.strip()
    except Exception:
        if "challenge" in current_url or "cloudflare" in driver.page_source.lower():
            page_text_summary = "Anti-bot / CAPTCHA challenge detected."
        else:
            page_text_summary = "Post-login element timed out; or UI changed."

    error_msg = f"Login failed. Page messages: {page_text_summary} | URL: {current_url}"
    
    # Log the full traceback context here in auth.py
    log.error(error_msg, exc_info=True)

    raise AuthenticationError(error_msg) from original_exc

def logout(driver: webdriver.Chrome) -> None:
    log.info("Logging out SiliconExpert …")

    driver.find_element(By.XPATH, "//span[@class='header-dropdown-btn']").click()
    logout_link = WebDriverWait(driver, 10).until(EC.element_to_be_clickable(LOGOUT_LINK))
    logout_link.click()

    log.info("Logout successful.")
    