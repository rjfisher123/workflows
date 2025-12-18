"""
Step 7: Log Alerts (Optional)
Append alert details to Excel or SharePoint list.
"""

from promptflow.core import tool
import pandas as pd
from datetime import datetime
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@tool
def log_alerts(alerts: dict, enable_logging: bool = True, log_file_path: str = "./alerts_log.xlsx") -> dict:
    """
    Log alert details to Excel file or SharePoint.
    
    Args:
        alerts: Notification results from send_teams_notifications
        enable_logging: Whether logging is enabled
        log_file_path: Path to Excel file for logging
        
    Returns:
        dict: Logging results
    """
    if not enable_logging:
        logger.info("Logging is disabled")
        return {
            "status": "skipped",
            "log_entries": [],
            "message": "Logging is disabled"
        }
    
    alerts_sent = alerts.get("alerts_sent", [])
    alerts_failed = alerts.get("alerts_failed", [])
    all_alerts = alerts_sent + alerts_failed
    
    if not all_alerts:
        logger.info("No alerts to log")
        return {
            "status": "success",
            "log_entries": [],
            "message": "No alerts to log"
        }
    
    try:
        logger.info(f"Logging {len(all_alerts)} alerts to {log_file_path}")
        
        # Prepare log entries
        log_entries = []
        for alert in all_alerts:
            entry = {
                "WorkPackageID": alert.get("work_package_id"),
                "Step": alert.get("current_step"),
                "DaysDelayed": alert.get("days_delayed"),
                "ContactedPerson": alert.get("recipient"),
                "RecipientType": alert.get("recipient_type"),
                "NotificationStatus": alert.get("notification_status", "unknown"),
                "Timestamp": alert.get("timestamp", datetime.now().isoformat()),
                "Error": alert.get("error", "")
            }
            log_entries.append(entry)
        
        # Create DataFrame
        new_df = pd.DataFrame(log_entries)
        
        # Check if log file exists and append, or create new
        if os.path.exists(log_file_path):
            try:
                existing_df = pd.read_excel(log_file_path, engine='openpyxl')
                combined_df = pd.concat([existing_df, new_df], ignore_index=True)
            except Exception as read_error:
                logger.warning(f"Could not read existing log file: {read_error}. Creating new file.")
                combined_df = new_df
        else:
            combined_df = new_df
        
        # Ensure directory exists
        log_dir = os.path.dirname(log_file_path)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Write to Excel
        combined_df.to_excel(log_file_path, index=False, engine='openpyxl')
        
        logger.info(f"Successfully logged {len(log_entries)} entries to {log_file_path}")
        
        return {
            "status": "success",
            "log_entries": log_entries,
            "log_file": log_file_path,
            "entries_logged": len(log_entries),
            "total_records": len(combined_df),
            "message": f"Logged {len(log_entries)} entries to {log_file_path}"
        }
        
    except Exception as e:
        logger.error(f"Logging error: {str(e)}")
        return {
            "status": "error",
            "log_entries": log_entries if 'log_entries' in locals() else [],
            "log_file": log_file_path,
            "message": f"Logging error: {str(e)}"
        }
