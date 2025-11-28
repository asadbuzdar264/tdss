"""
TDSS 3.0 Notification Manager
Central hub for all system alerts. Handles queuing and routing.
"""

import logging
import threading
import queue
import time
from typing import Dict, Any
from notifications.email_provider import EmailProvider

logger = logging.getLogger(__name__)

class NotificationType:
    TRADE = "TRADE"
    ERROR = "ERROR"
    INFO = "INFO"
    SUMMARY = "SUMMARY"

class NotificationManager:
    """
    Async notification manager.
    Decouples trading loop from alerting latency.
    """
    
    def __init__(self):
        self.queue = queue.Queue()
        self.email_provider = EmailProvider()
        self.running = False
        self.worker_thread = None
        self.user_email = "user@example.com" # TODO: Load from config

    def start(self):
        """Start the worker thread."""
        self.running = True
        self.worker_thread = threading.Thread(target=self._worker, daemon=True)
        self.worker_thread.start()
        logger.info("Notification Manager started.")

    def stop(self):
        """Stop the worker thread."""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=2.0)

    def send(self, type: str, subject: str, message: str):
        """Queue a notification."""
        self.queue.put({
            "type": type,
            "subject": subject,
            "message": message,
            "timestamp": time.time()
        })

    def _worker(self):
        """Process the queue."""
        while self.running:
            try:
                item = self.queue.get(timeout=1.0)
                self._process_item(item)
                self.queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                logger.error(f"Notification worker error: {e}")

    def _process_item(self, item: Dict[str, Any]):
        """Route notification to providers."""
        subject = item['subject']
        message = item['message']
        n_type = item['type']
        
        # Log locally
        logger.info(f"NOTIFY [{n_type}]: {subject}")
        
        # Send Email for critical/trade events
        if n_type in [NotificationType.TRADE, NotificationType.ERROR, NotificationType.SUMMARY]:
            self.email_provider.send(self.user_email, subject, message)
            
        # TODO: Add Telegram/SMS support here
