import logging
import requests
from typing import Optional

logger = logging.getLogger("Antigravity.Alerts.Telegram")

class TelegramAlertChannel:
    """
    Alert channel for sending notifications via Telegram Bot API.
    """
    def __init__(self, bot_token: str, chat_id: str):
        """
        Initialize Telegram channel.
        
        Args:
            bot_token: Telegram Bot API Token
            chat_id: Target Chat ID
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"

    def send_alert(self, title: str, message: str, level: str = 'INFO'):
        """
        Send an alert to Telegram.
        
        Args:
            title: Alert title
            message: Alert body
            level: Alert severity
        """
        # Add emoji based on level
        emoji = "ℹ️"
        if level == 'WARNING':
            emoji = "⚠️"
        elif level == 'ERROR':
            emoji = "❌"
        elif level == 'CRITICAL':
            emoji = "🚨"
            
        full_message = f"{emoji} *{title}*\n\n{message}"
        
        payload = {
            'chat_id': self.chat_id,
            'text': full_message,
            'parse_mode': 'Markdown'
        }
        
        try:
            response = requests.post(self.api_url, json=payload, timeout=10)
            response.raise_for_status()
            logger.debug(f"Telegram alert sent: {title}")
        except Exception as e:
            logger.error(f"Failed to send Telegram alert: {e}")
