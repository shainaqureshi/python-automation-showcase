"""
Email Notification System
Demonstrates automated email alerts with templates and attachments.
"""

import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from datetime import datetime
from typing import List, Optional

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class EmailNotifier:
    """
    Sends automated email notifications with support for templates and attachments.
    """
    
    def __init__(self, smtp_server, smtp_port, from_email, password):
        """
        Initialize email notifier.
        
        Args:
            smtp_server: SMTP server address
            smtp_port: SMTP port number
            from_email: Sender email address
            password: Email password or app-specific password
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.from_email = from_email
        self.password = password
    
    def create_message(self, 
                      to_emails: List[str],
                      subject: str,
                      body: str,
                      html: bool = False,
                      attachments: Optional[List[str]] = None) -> MIMEMultipart:
        """
        Create email message with optional attachments.
        
        Args:
            to_emails: List of recipient email addresses
            subject: Email subject
            body: Email body content
            html: Whether body is HTML formatted
            attachments: List of file paths to attach
            
        Returns:
            MIMEMultipart message object
        """
        message = MIMEMultipart()
        message['From'] = self.from_email
        message['To'] = ', '.join(to_emails)
        message['Subject'] = subject
        message['Date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S')
        
        # Attach body
        mime_type = 'html' if html else 'plain'
        message.attach(MIMEText(body, mime_type))
        
        # Attach files
        if attachments:
            for filepath in attachments:
                self._attach_file(message, filepath)
        
        return message
    
    def _attach_file(self, message: MIMEMultipart, filepath: str):
        """
        Attach a file to the email message.
        
        Args:
            message: Email message object
            filepath: Path to file to attach
        """
        try:
            path = Path(filepath)
            if not path.exists():
                logger.warning(f"Attachment not found: {filepath}")
                return
            
            with open(filepath, 'rb') as file:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(file.read())
            
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename= {path.name}'
            )
            message.attach(part)
            logger.info(f"Attached file: {path.name}")
            
        except Exception as e:
            logger.error(f"Error attaching file {filepath}: {str(e)}")
    
    def send_email(self,
                   to_emails: List[str],
                   subject: str,
                   body: str,
                   html: bool = False,
                   attachments: Optional[List[str]] = None) -> bool:
        """
        Send email notification.
        
        Args:
            to_emails: List of recipient email addresses
            subject: Email subject
            body: Email body content
            html: Whether body is HTML formatted
            attachments: List of file paths to attach
            
        Returns:
            True if successful, False otherwise
        """
        try:
            logger.info(f"Sending email to {', '.join(to_emails)}")
            
            # Create message
            message = self.create_message(to_emails, subject, body, html, attachments)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.from_email, self.password)
                server.send_message(message)
            
            logger.info("Email sent successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {str(e)}")
            return False
    
    def send_alert(self, alert_type: str, message: str, recipients: List[str]) -> bool:
        """
        Send formatted alert email.
        
        Args:
            alert_type: Type of alert (ERROR, WARNING, INFO)
            message: Alert message
            recipients: List of recipient emails
            
        Returns:
            True if successful, False otherwise
        """
        subject = f"[{alert_type}] Automation Alert - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        body = f"""
        Alert Type: {alert_type}
        Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
        
        Message:
        {message}
        
        ---
        This is an automated message from the Python Automation System.
        """
        
        return self.send_email(recipients, subject, body)


def main():
    """
    Example usage (requires configuration).
    """
    # NOTE: For demonstration only - use environment variables for credentials
    print("EmailNotifier Example")
    print("---------------------")
    print("This module demonstrates email notification functionality.")
    print("Configure your SMTP settings in config.yaml to use.")
    print("\nExample usage:")
    print("""
    from notifier import EmailNotifier
    
    notifier = EmailNotifier(
        smtp_server="smtp.gmail.com",
        smtp_port=587,
        from_email="your-email@gmail.com",
        password="your-app-password"  # Use environment variable!
    )
    
    # Send simple notification
    notifier.send_email(
        to_emails=["recipient@example.com"],
        subject="Test Notification",
        body="This is an automated test message."
    )
    
    # Send alert
    notifier.send_alert(
        alert_type="INFO",
        message="Data processing completed successfully",
        recipients=["team@example.com"]
    )
    """)


if __name__ == "__main__":
    main()
