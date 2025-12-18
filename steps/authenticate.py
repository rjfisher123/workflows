"""
Step 2: Authenticate
Enter username and password, submit login form, wait for dashboard to load.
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
RETRY_DELAY = 5  # seconds


@tool
def authenticate(browser_session: dict, username: str, password: str) -> dict:
    """
    Authenticate to iSite with provided credentials.
    
    Args:
        browser_session: Browser session from launch_browser step
        username: iSite username
        password: iSite password
        
    Returns:
        dict: Authenticated session information
    """
    if browser_session.get("status") == "error":
        return browser_session
    
    driver = browser_session.get("driver")
    
    for attempt in range(MAX_RETRIES):
        try:
            logger.info(f"Authentication attempt {attempt + 1}/{MAX_RETRIES}")
            
            # Wait for login form to be present
            wait = WebDriverWait(driver, 20)
            
            # Find and fill username field
            # Update selectors based on actual iSite login page
            username_field = wait.until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            username_field.clear()
            username_field.send_keys(username)
            
            # Find and fill password field
            password_field = wait.until(
                EC.presence_of_element_located((By.ID, "password"))
            )
            password_field.clear()
            password_field.send_keys(password)
            
            # Click login button
            login_button = wait.until(
                EC.element_to_be_clickable((By.ID, "loginButton"))
            )
            login_button.click()
            
            # Wait for dashboard to load (update selector for actual dashboard element)
            wait.until(
                EC.presence_of_element_located((By.ID, "dashboard"))
            )
            
            logger.info("Authentication successful")
            
            return {
                "status": "success",
                "driver": driver,
                "message": "Successfully authenticated to iSite"
            }
            
        except TimeoutException as e:
            logger.warning(f"Authentication timeout on attempt {attempt + 1}: {str(e)}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY)
                driver.refresh()
            else:
                return {
                    "status": "error",
                    "driver": driver,
                    "message": f"Authentication failed after {MAX_RETRIES} attempts: {str(e)}"
                }
                
        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            return {
                "status": "error",
                "driver": driver,
                "message": f"Authentication error: {str(e)}"
            }
    
    return {
        "status": "error",
        "driver": driver,
        "message": "Authentication failed - unknown error"
    }
