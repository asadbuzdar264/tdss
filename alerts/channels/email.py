import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Union

logger = logging.getLogger("Antigravity.Alerts.Email")

class EmailAlertChannel:
    """
    Alert channel for sending notifications via SMTP Email.
    """
    def __init__(self, smtp_server: str, smtp_port: int, 
                 username: str, password: str, 
                 from_addr: str, to_addrs: Union[str, List[str]]):
        """
        Initialize Email channel.
        
        Args:
            smtp_server: SMTP Server address (e.g., smtp.gmail.com)
            smtp_port: SMTP Port (e.g., 587)
            username: SMTP Username
            password: SMTP Password
            from_addr: Sender email address
            to_addrs: Recipient email address(es)
        """
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.from_addr = from_addr
        
        if isinstance(to_addrs, str):
            self.to_addrs = [to_addrs]
        else:
            self.to_addrs = to_addrs

    def send_alert(self, title: str, message: str, level: str = 'INFO'):
        """
        Send an alert via Email.
        
        Args:
            title: Alert title (Subject)
            message: Alert body
            level: Alert severity
        """
        subject = f"[{level}] {title}"
        
        msg = MIMEMultipart()
        msg['From'] = self.from_addr
        msg['To'] = ", ".join(self.to_addrs)
        msg['Subject'] = subject
        
        body = f"Alert Level: {level}\n\n{message}"
        msg.attach(MIMEText(body, 'plain'))
        
        try:
            # Connect to SMTP Server
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls() # Secure the connection
            server.login(self.username, self.password)
            
            # Send Email
            text = msg.as_string()
            server.sendmail(self.from_addr, self.to_addrs, text)
            server.quit()
            
            logger.debug(f"Email alert sent: {title}")
        except Exception as e:
            logger.error(f"Failed to send Email alert: {e}")
