# Email Notification System

Automated email alerting system with template support and attachment handling.

## Features

- **SMTP Integration**: Works with Gmail, Outlook, and other SMTP servers
- **Templates**: Structured email formatting
- **Attachments**: Support for file attachments
- **Alert Types**: Pre-formatted alert messages (ERROR, WARNING, INFO)
- **Logging**: Comprehensive email delivery logging

## Usage

```python
from notifier import EmailNotifier
import os

# Initialize (use environment variables for credentials!)
notifier = EmailNotifier(
    smtp_server="smtp.gmail.com",
    smtp_port=587,
    from_email="your-email@gmail.com",
    password=os.getenv("EMAIL_PASSWORD")
)

# Send notification
notifier.send_email(
    to_emails=["recipient@example.com"],
    subject="Automation Report",
    body="Process completed successfully.",
    attachments=["report.csv"]
)

# Send alert
notifier.send_alert(
    alert_type="ERROR",
    message="Data validation failed",
    recipients=["team@example.com"]
)
```

## Security

⚠️ **Never hardcode credentials!** Use environment variables or secure configuration management.

For Gmail, use [App Passwords](https://support.google.com/accounts/answer/185833).

## Configuration

Store credentials in `.env` file:
```
EMAIL_PASSWORD=your-app-password
```
