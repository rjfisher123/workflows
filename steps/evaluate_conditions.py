"""
Step 5: Evaluate Conditions
Identify work packages stuck at Step 11 or Step 15 for more than threshold days.
"""

from promptflow.core import tool
from datetime import datetime, timedelta
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Steps that require monitoring
STEP_11 = 11  # Notify AssignedTAM
STEP_15 = 15  # Notify ContractingOfficer


@tool
def evaluate_conditions(work_packages: dict, delay_threshold_days: int = 2) -> dict:
    """
    Evaluate work packages for delay conditions.
    
    Args:
        work_packages: Extracted work package data
        delay_threshold_days: Number of days threshold for alerting
        
    Returns:
        dict: Work packages requiring notification
    """
    if work_packages.get("status") == "error":
        return work_packages
    
    packages = work_packages.get("work_packages", [])
    delayed_packages = []
    
    try:
        logger.info(f"Evaluating {len(packages)} work packages for delays > {delay_threshold_days} days")
        
        current_date = datetime.now()
        threshold_date = current_date - timedelta(days=delay_threshold_days)
        
        for package in packages:
            work_package_id = package.get("work_package_id")
            current_step = package.get("current_step")
            last_updated_str = package.get("last_updated_date")
            assigned_tam = package.get("assigned_tam")
            contracting_officer = package.get("contracting_officer")
            
            # Skip if missing required data
            if not all([work_package_id, current_step, last_updated_str]):
                logger.warning(f"Skipping package with missing data: {work_package_id}")
                continue
            
            # Parse last updated date
            try:
                last_updated_date = datetime.fromisoformat(last_updated_str)
            except (ValueError, TypeError):
                logger.warning(f"Invalid date for package {work_package_id}: {last_updated_str}")
                continue
            
            # Calculate days delayed
            days_delayed = (current_date - last_updated_date).days
            
            # Check if package meets delay conditions
            if current_step == STEP_11 and last_updated_date < threshold_date:
                # Step 11: Notify AssignedTAM
                delayed_packages.append({
                    "work_package_id": work_package_id,
                    "current_step": current_step,
                    "days_delayed": days_delayed,
                    "recipient": assigned_tam,
                    "recipient_type": "TAM",
                    "last_updated_date": last_updated_str,
                    "notification_required": True
                })
                logger.info(f"Package {work_package_id} stuck at Step 11 for {days_delayed} days - will notify TAM: {assigned_tam}")
                
            elif current_step == STEP_15 and last_updated_date < threshold_date:
                # Step 15: Notify ContractingOfficer
                delayed_packages.append({
                    "work_package_id": work_package_id,
                    "current_step": current_step,
                    "days_delayed": days_delayed,
                    "recipient": contracting_officer,
                    "recipient_type": "Contracting Officer",
                    "last_updated_date": last_updated_str,
                    "notification_required": True
                })
                logger.info(f"Package {work_package_id} stuck at Step 15 for {days_delayed} days - will notify CO: {contracting_officer}")
        
        logger.info(f"Found {len(delayed_packages)} work packages requiring notification")
        
        # Summary statistics
        step_11_count = sum(1 for p in delayed_packages if p["current_step"] == STEP_11)
        step_15_count = sum(1 for p in delayed_packages if p["current_step"] == STEP_15)
        
        return {
            "status": "success",
            "delayed_packages": delayed_packages,
            "total_delayed": len(delayed_packages),
            "step_11_count": step_11_count,
            "step_15_count": step_15_count,
            "threshold_days": delay_threshold_days,
            "message": f"Found {step_11_count} packages at Step 11 and {step_15_count} at Step 15 requiring notification"
        }
        
    except Exception as e:
        logger.error(f"Evaluation error: {str(e)}")
        return {
            "status": "error",
            "delayed_packages": [],
            "total_delayed": 0,
            "message": f"Evaluation error: {str(e)}"
        }
