"""SiliconExpert part lookup and compliance data extraction."""

import random
import time

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    WebDriverException,
)
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from constants import MAX_RETRIES, PAGE_TIMEOUT, SEARCH_TIMEOUT, SE_SEARCH_URL
from logger import log
from schemas import ComplianceResult

# ── Selectors ─────────────────────────────────────────────────────────────────

SEARCHBOX_INPUT = (By.ID, "input-searchbox")

_ROHS_SELECTORS = ["//p[@class='text rohs-version']"]

_REACH_SELECTORS = ["//tbody/tr[@role='row']/td[11]"]

_COMPLIANCE_TAB_SELECTORS = [
    (By.XPATH,       "//a[contains(text(),'Compliance') or contains(text(),'compliance')]"),
    (By.XPATH,       "//button[contains(text(),'Compliance') or contains(text(),'compliance')]"),
    (By.XPATH,       "//li[contains(text(),'Compliance')]"),
    (By.CSS_SELECTOR,"[class*='compliance-tab'], [data-tab*='compliance'], [href*='compliance']"),
]


# ── Public API ────────────────────────────────────────────────────────────────

@retry(
    retry=retry_if_exception_type(WebDriverException),
    stop=stop_after_attempt(MAX_RETRIES),
    wait=wait_exponential(multiplier=1, min=3, max=15),
    reraise=True,
)
def lookup_part(driver: webdriver.Chrome, mpn: str, delay: float = 2.0) -> ComplianceResult:
    """
    Search SiliconExpert for *mpn* and return extracted compliance data.
    Retries up to MAX_RETRIES times on transient WebDriver errors.
    """
    result = ComplianceResult(mpn=mpn)
    wait   = WebDriverWait(driver, SEARCH_TIMEOUT)

    try:
        _search(driver, wait, mpn, delay)

        result.rohs  = _extract_compliance_value(driver, _ROHS_SELECTORS)
        result.reach = _extract_compliance_value(driver, _REACH_SELECTORS)

        log.info(f"  [{mpn}]  RoHS={result.rohs!r}  REACH={result.reach!r}")

    except TimeoutException as exc:
        result.error = f"Timeout: {exc}"
        log.warning(f"  [{mpn}] Timeout — {exc}")
    except NoSuchElementException as exc:
        result.error = f"Element not found: {exc}"
        log.warning(f"  [{mpn}] Element missing — {exc}")
    except Exception as exc:
        result.error = str(exc)
        log.error(f"  [{mpn}] Unexpected error — {exc}", exc_info=True)

    return result


# ── Private helpers ───────────────────────────────────────────────────────────

def _search(driver: webdriver.Chrome, wait: WebDriverWait, mpn: str, delay: float) -> None:
    driver.get(f"{SE_SEARCH_URL}?text={mpn}")


def _extract_compliance_value(driver: webdriver.Chrome, selectors: list[str]) -> str:
    """Try each selector in order; return the first meaningful text, or 'Not Found'."""
    for sel in selectors:
        by = By.XPATH if sel.startswith("//") else By.CSS_SELECTOR
        try:
            for el in driver.find_elements(by, sel):
                text = el.text.strip()
                if text and text.lower() not in ("", "-", "n/a", "na"):
                    return _normalise(text)
        except Exception:
            pass
    return "Not Found"

def _normalise(raw: str) -> str:
    """Standardise scraped text → Yes / No / Exempt / raw / Not Found."""
    t = raw.strip().lower()
    if any(w in t for w in ("yes", "compliant", "conform", "pass", "2015/863", "unaffected")):
        return "Yes"
    if any(w in t for w in ("exempt", "exemption")):
        return "Exempt"
    if any(w in t for w in ("no", "non-compliant", "not compliant", "fail", "affected")):
        return "No"
    return raw if len(raw) < 80 else "Not Found"