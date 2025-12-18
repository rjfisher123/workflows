"""
Step 1: Launch Browser
Open default browser and navigate to iSite URL.
"""

from promptflow.core import tool
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@tool
def launch_browser(isite_url: str) -> dict:
    """
    Launch browser and navigate to iSite URL.
    
    Args:
        isite_url: The URL of the iSite application
        
    Returns:
        dict: Browser session information
    """
    logger.info(f"Launching browser and navigating to: {isite_url}")
    
    try:
        # Configure Chrome options
        chrome_options = Options()
        chrome_options.add_argument("--start-maximized")
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--disable-popup-blocking")
        # Uncomment for headless mode in production
        # chrome_options.add_argument("--headless")
        
        # Initialize WebDriver
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # Set implicit wait for elements
        driver.implicitly_wait(10)
        
        # Navigate to iSite URL
        driver.get(isite_url)
        
        logger.info("Browser launched successfully")
        
        return {
            "status": "success",
            "driver": driver,
            "url": isite_url,
            "message": "Browser launched and navigated to iSite"
        }
        
    except Exception as e:
        logger.error(f"Failed to launch browser: {str(e)}")
        return {
            "status": "error",
            "driver": None,
            "url": isite_url,
            "message": f"Failed to launch browser: {str(e)}"
        }
