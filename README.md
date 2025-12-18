# iSight Work Package Monitor

An automated PromptFlow workflow for monitoring work packages in iSite to ensure no package remains at step 11 or step 15 for more than 2 days.

## Goal

Automate the monitoring of work packages in iSite and notify the assigned TAM or Contracting Officer via Microsoft Teams when delays are detected.

## Features

- **Automated Browser Automation**: Uses Selenium to navigate iSite and extract work package data
- **Smart Delay Detection**: Identifies work packages stuck at critical steps (11 and 15)
- **Teams Notifications**: Sends targeted notifications to TAMs (Step 11) or Contracting Officers (Step 15)
- **Alert Logging**: Optional Excel/SharePoint logging of all alerts
- **Retry Logic**: Built-in retry mechanisms for login and navigation
- **Error Handling**: Comprehensive error handling and logging

## Workflow Steps

1. **Launch Browser** - Open browser and navigate to iSite URL
2. **Authenticate** - Login with credentials (with retry logic)
3. **Navigate to Work Packages** - Access the work package table
4. **Extract Table Data** - Scrape work package information:
   - WorkPackageID
   - CurrentStep
   - LastUpdatedDate
   - AssignedTAM
   - ContractingOfficer
5. **Evaluate Conditions** - Identify packages exceeding delay threshold
6. **Send Teams Notifications** - Alert appropriate personnel
7. **Log Alerts** - Record alerts to Excel/SharePoint (optional)
8. **Cleanup** - Close browser and release resources

## File Structure

```
/workspace/
├── flow.dag.yaml          # Main PromptFlow DAG definition
├── requirements.txt       # Python dependencies
├── .env.sample           # Sample environment configuration
├── README.md             # This file
└── steps/
    ├── launch_browser.py
    ├── authenticate.py
    ├── navigate_to_work_packages.py
    ├── extract_table_data.py
    ├── evaluate_conditions.py
    ├── send_teams_notifications.py
    ├── log_alerts.py
    └── cleanup_browser.py
```

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Configure environment variables (copy `.env.sample` to `.env` and fill in values):
   ```bash
   cp .env.sample .env
   ```

3. Set up Microsoft Teams Incoming Webhook:
   - Go to your Teams channel
   - Click "..." > "Connectors"
   - Add "Incoming Webhook"
   - Copy the webhook URL to your configuration

## Configuration

### Inputs

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `isite_url` | string | iSite application URL | - |
| `isite_username` | string | iSite login username | - |
| `isite_password` | string | iSite login password (secret) | - |
| `teams_webhook_url` | string | Teams webhook URL | - |
| `delay_threshold_days` | int | Days before alerting | 2 |
| `enable_logging` | bool | Enable Excel logging | true |
| `log_file_path` | string | Path to log file | ./alerts_log.xlsx |

### Notification Rules

- **Step 11**: Notify AssignedTAM if package stuck > 2 days
- **Step 15**: Notify ContractingOfficer if package stuck > 2 days

## Running the Flow

### Using PromptFlow CLI

```bash
# Run with default inputs
pf flow run --file flow.dag.yaml

# Run with custom inputs
pf flow run --file flow.dag.yaml --inputs isite_url="https://isite.example.com" delay_threshold_days=3
```

### Scheduling (Daily at 8:00 AM PST)

For Power Automate Desktop integration, create a scheduled task or use Azure Logic Apps to trigger the flow daily at 8:00 AM PST.

## Customization

### Updating Selectors

The UI selectors in the step files may need to be updated based on your specific iSite implementation:

- `steps/authenticate.py` - Login form selectors (username, password, login button)
- `steps/navigate_to_work_packages.py` - Navigation menu and table selectors
- `steps/extract_table_data.py` - Table row and column selectors

### Adjusting Column Indices

In `steps/extract_table_data.py`, update the `COLUMN_INDICES` dictionary to match your table structure:

```python
COLUMN_INDICES = {
    "work_package_id": 0,
    "current_step": 1,
    "last_updated_date": 2,
    "assigned_tam": 3,
    "contracting_officer": 4
}
```

## Security Notes

- Store credentials securely using environment variables or Azure Key Vault
- The `isite_password` input is marked as `is_secret: true` in the flow
- Never commit credentials to version control

## Troubleshooting

### Common Issues

1. **Login failures**: Check credentials and update login form selectors
2. **Table not found**: Update navigation selectors for your iSite version
3. **Teams notifications failing**: Verify webhook URL and network connectivity
4. **Date parsing errors**: Adjust date format in `extract_table_data.py`

### Logging

All steps include detailed logging. Check console output or configure logging to a file for debugging.

## License

Internal use only.
