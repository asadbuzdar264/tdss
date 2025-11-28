"""
TDSS 3.0 Email Provider
Handles sending emails via SMTP (Gmail/Outlook).
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import logging
import os

logger = logging.getLogger(__name__)

class EmailProvider:
    def __init__(self, smtp_server="smtp.gmail.com", smtp_port=587):
        self.server = smtp_server
        self.port = smtp_port
        self.username = os.getenv("EMAIL_USER")
        self.password = os.getenv("EMAIL_PASS") # App Password
        self.enabled = bool(self.username and self.password)
        
        if not self.enabled:
            logger.warning("EmailProvider disabled: EMAIL_USER/EMAIL_PASS not set.")

    def send(self, to_addr: str, subject: str, body: str, is_html: bool = False):
        """Send an email."""
        if not self.enabled:
            return False
            
        try:
            msg = MIMEMultipart()
            msg['From'] = self.username
            msg['To'] = to_addr
            msg['Subject'] = f"[TDSS 3.0] {subject}"
            
            type_str = 'html' if is_html else 'plain'
            msg.attach(MIMEText(body, type_str))
            
            with smtplib.SMTP(self.server, self.port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
                
            logger.info(f"Email sent to {to_addr}: {subject}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to send email: {e}")
            return False
