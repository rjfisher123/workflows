"""
Step 4: Extract Table Data
Use UI selectors to scrape rows from the work package table.
"""

from promptflow.core import tool
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@tool
def extract_table_data(session: dict) -> dict:
    """
    Extract work package data from the table.
    
    Args:
        session: Browser session with work packages table loaded
        
    Returns:
        dict: Extracted work package data
    """
    if session.get("status") == "error":
        return session
    
    driver = session.get("driver")
    work_packages = []
    
    try:
        logger.info("Extracting work package table data")
        
        wait = WebDriverWait(driver, 10)
        
        # Find all table rows (skip header row)
        # Update selectors based on actual table structure
        table_rows = driver.find_elements(
            By.CSS_SELECTOR, 
            "table.work-packages tbody tr, #workPackagesTable tbody tr"
        )
        
        logger.info(f"Found {len(table_rows)} work package rows")
        
        # Define column indices (update based on actual table structure)
        # Assuming columns: WorkPackageID, CurrentStep, LastUpdatedDate, AssignedTAM, ContractingOfficer
        COLUMN_INDICES = {
            "work_package_id": 0,
            "current_step": 1,
            "last_updated_date": 2,
            "assigned_tam": 3,
            "contracting_officer": 4
        }
        
        for row_index, row in enumerate(table_rows):
            try:
                cells = row.find_elements(By.TAG_NAME, "td")
                
                if len(cells) < 5:
                    logger.warning(f"Row {row_index} has insufficient columns, skipping")
                    continue
                
                # Extract cell values
                work_package_id = cells[COLUMN_INDICES["work_package_id"]].text.strip()
                current_step_text = cells[COLUMN_INDICES["current_step"]].text.strip()
                last_updated_text = cells[COLUMN_INDICES["last_updated_date"]].text.strip()
                assigned_tam = cells[COLUMN_INDICES["assigned_tam"]].text.strip()
                contracting_officer = cells[COLUMN_INDICES["contracting_officer"]].text.strip()
                
                # Parse current step (extract number)
                try:
                    current_step = int(''.join(filter(str.isdigit, current_step_text)))
                except ValueError:
                    current_step = 0
                    logger.warning(f"Could not parse step number from: {current_step_text}")
                
                # Parse last updated date
                try:
                    # Adjust date format based on actual iSite format
                    last_updated_date = datetime.strptime(last_updated_text, "%m/%d/%Y")
                except ValueError:
                    try:
                        last_updated_date = datetime.strptime(last_updated_text, "%Y-%m-%d")
                    except ValueError:
                        last_updated_date = None
                        logger.warning(f"Could not parse date: {last_updated_text}")
                
                work_package = {
                    "work_package_id": work_package_id,
                    "current_step": current_step,
                    "last_updated_date": last_updated_date.isoformat() if last_updated_date else None,
                    "last_updated_date_raw": last_updated_text,
                    "assigned_tam": assigned_tam,
                    "contracting_officer": contracting_officer
                }
                
                work_packages.append(work_package)
                logger.debug(f"Extracted work package: {work_package_id}")
                
            except Exception as row_error:
                logger.warning(f"Error extracting row {row_index}: {str(row_error)}")
                continue
        
        logger.info(f"Successfully extracted {len(work_packages)} work packages")
        
        return {
            "status": "success",
            "work_packages": work_packages,
            "total_count": len(work_packages),
            "message": f"Extracted {len(work_packages)} work packages"
        }
        
    except Exception as e:
        logger.error(f"Table extraction error: {str(e)}")
        return {
            "status": "error",
            "work_packages": [],
            "total_count": 0,
            "message": f"Table extraction error: {str(e)}"
        }
