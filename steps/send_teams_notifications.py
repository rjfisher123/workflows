"""
Step 6: Send Teams Notifications
Use Microsoft Teams connector to send notifications for delayed work packages.
"""

from promptflow.core import tool
import pymsteams
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@tool
def send_teams_notifications(delayed_packages: dict, webhook_url: str) -> dict:
    """
    Send Microsoft Teams notifications for delayed work packages.
    
    Args:
        delayed_packages: Work packages requiring notification
        webhook_url: Microsoft Teams webhook URL
        
    Returns:
        dict: Results of notification attempts
    """
    if delayed_packages.get("status") == "error":
        return delayed_packages
    
    packages = delayed_packages.get("delayed_packages", [])
    alerts_sent = []
    alerts_failed = []
    
    if not packages:
        logger.info("No delayed packages to notify about")
        return {
            "status": "success",
            "alerts_sent": [],
            "alerts_failed": [],
            "total_sent": 0,
            "total_failed": 0,
            "message": "No notifications required"
        }
    
    if not webhook_url:
        logger.error("Teams webhook URL not provided")
        return {
            "status": "error",
            "alerts_sent": [],
            "alerts_failed": packages,
            "total_sent": 0,
            "total_failed": len(packages),
            "message": "Teams webhook URL not configured"
        }
    
    try:
        logger.info(f"Sending {len(packages)} Teams notifications")
        
        for package in packages:
            work_package_id = package.get("work_package_id")
            current_step = package.get("current_step")
            days_delayed = package.get("days_delayed")
            recipient = package.get("recipient")
            recipient_type = package.get("recipient_type")
            
            try:
                # Create Teams message card
                teams_message = pymsteams.connectorcard(webhook_url)
                
                # Set message title
                teams_message.title(f"⚠️ Work Package Alert: {work_package_id}")
                
                # Set message color based on severity
                if days_delayed > 5:
                    teams_message.color("FF0000")  # Red for critical
                elif days_delayed > 3:
                    teams_message.color("FFA500")  # Orange for warning
                else:
                    teams_message.color("FFFF00")  # Yellow for attention
                
                # Build message text
                message_text = (
                    f"Work package **{work_package_id}** is stuck at step **{current_step}** "
                    f"for over **{days_delayed} days**.\n\n"
                    f"Please check what's holding it up.\n\n"
                    f"**Assigned {recipient_type}:** {recipient}"
                )
                teams_message.text(message_text)
                
                # Add action button (optional - link to iSite work package)
                # teams_message.addLinkButton("View in iSite", f"https://isite.example.com/workpackages/{work_package_id}")
                
                # Send the message
                teams_message.send()
                
                # Record successful alert
                alert_record = {
                    "work_package_id": work_package_id,
                    "current_step": current_step,
                    "days_delayed": days_delayed,
                    "recipient": recipient,
                    "recipient_type": recipient_type,
                    "notification_status": "sent",
                    "timestamp": datetime.now().isoformat()
                }
                alerts_sent.append(alert_record)
                
                logger.info(f"Notification sent for package {work_package_id} to {recipient}")
                
            except Exception as send_error:
                logger.error(f"Failed to send notification for {work_package_id}: {str(send_error)}")
                alerts_failed.append({
                    **package,
                    "notification_status": "failed",
                    "error": str(send_error),
                    "timestamp": datetime.now().isoformat()
                })
        
        total_sent = len(alerts_sent)
        total_failed = len(alerts_failed)
        
        logger.info(f"Notifications complete: {total_sent} sent, {total_failed} failed")
        
        return {
            "status": "success" if total_failed == 0 else "partial",
            "alerts_sent": alerts_sent,
            "alerts_failed": alerts_failed,
            "total_sent": total_sent,
            "total_failed": total_failed,
            "message": f"Sent {total_sent} notifications, {total_failed} failed"
        }
        
    except Exception as e:
        logger.error(f"Notification error: {str(e)}")
        return {
            "status": "error",
            "alerts_sent": alerts_sent,
            "alerts_failed": alerts_failed + [p for p in packages if p not in alerts_failed],
            "total_sent": len(alerts_sent),
            "total_failed": len(packages) - len(alerts_sent),
            "message": f"Notification error: {str(e)}"
        }
