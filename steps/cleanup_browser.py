"""
Cleanup: Close Browser Session
Close browser session and release resources.
"""

from promptflow.core import tool
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@tool
def cleanup_browser(session: dict, alerts_result: dict) -> dict:
    """
    Close browser session and cleanup resources.
    
    Args:
        session: Browser session to close
        alerts_result: Results from notification step (for final status)
        
    Returns:
        dict: Cleanup status and final summary
    """
    driver = session.get("driver") if session else None
    
    try:
        if driver:
            logger.info("Closing browser session")
            driver.quit()
            logger.info("Browser session closed successfully")
        else:
            logger.warning("No browser session to close")
        
        # Compile final summary
        total_sent = alerts_result.get("total_sent", 0) if alerts_result else 0
        total_failed = alerts_result.get("total_failed", 0) if alerts_result else 0
        
        return {
            "status": "success",
            "browser_closed": True,
            "summary": {
                "notifications_sent": total_sent,
                "notifications_failed": total_failed,
                "completed_at": __import__('datetime').datetime.now().isoformat()
            },
            "message": f"Cleanup complete. Sent {total_sent} notifications, {total_failed} failed."
        }
        
    except Exception as e:
        logger.error(f"Cleanup error: {str(e)}")
        return {
            "status": "error",
            "browser_closed": False,
            "message": f"Cleanup error: {str(e)}"
        }
