"""
Step 3: Navigate to Work Package Section
Click through menu or search to reach the work package table.
"""

from promptflow.core import tool
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

MAX_RETRIES = 3
RETRY_DELAY = 3  # seconds


@tool
def navigate_to_work_packages(authenticated_session: dict) -> dict:
    """
    Navigate to the work packages section in iSite.
    
    Args:
        authenticated_session: Authenticated browser session
        
    Returns:
        dict: Session with work packages table loaded
    """
    if authenticated_session.get("status") == "error":
        return authenticated_session
    
    driver = authenticated_session.get("driver")
    
    for attempt in range(MAX_RETRIES):
        try:
            logger.info(f"Navigation attempt {attempt + 1}/{MAX_RETRIES}")
            
            wait = WebDriverWait(driver, 20)
            
            # Navigate to Work Packages menu
            # Update selectors based on actual iSite navigation
            
            # Click on main menu (if hamburger menu exists)
            try:
                menu_button = wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, ".menu-toggle, #mainMenu"))
                )
                menu_button.click()
                time.sleep(1)
            except TimeoutException:
                logger.info("No menu toggle found, proceeding with direct navigation")
            
            # Click on Work Packages link
            work_packages_link = wait.until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Work Packages')]"))
            )
            work_packages_link.click()
            
            # Wait for work packages table to load
            work_packages_table = wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "table.work-packages, #workPackagesTable"))
            )
            
            # Additional wait for table data to populate
            time.sleep(2)
            
            logger.info("Successfully navigated to work packages section")
            
            return {
                "status": "success",
                "driver": driver,
                "table_element": work_packages_table,
                "message": "Work packages table loaded successfully"
            }
            
        except TimeoutException as e:
            logger.warning(f"Navigation timeout on attempt {attempt + 1}: {str(e)}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
                driver.refresh()
            else:
                return {
                    "status": "error",
                    "driver": driver,
                    "table_element": None,
                    "message": f"Navigation failed after {MAX_RETRIES} attempts: {str(e)}"
                }
                
        except Exception as e:
            logger.error(f"Navigation error: {str(e)}")
            return {
                "status": "error",
                "driver": driver,
                "table_element": None,
                "message": f"Navigation error: {str(e)}"
            }
    
    return {
        "status": "error",
        "driver": driver,
        "table_element": None,
        "message": "Navigation failed - unknown error"
    }
