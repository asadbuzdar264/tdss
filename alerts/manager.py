import logging
from typing import Dict, Any, List, Optional
import datetime
import os
import pandas as pd

logger = logging.getLogger("Antigravity.Alerts")

class AlertManager:
    """
    Central manager for dispatching system alerts to various channels.
    """
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the AlertManager.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
        self.channels: List[Any] = []
        self.last_alert_times: Dict[str, float] = {}
        self.throttle_interval = config.get('alerts', {}).get('throttle_interval', 60.0)
        
        # Scheduling Config
        self.scheduling_enabled = config.get('alerts', {}).get('scheduling_enabled', False)
        self.quiet_hours_start = config.get('alerts', {}).get('quiet_hours_start', 22) # 10 PM
        self.quiet_hours_end = config.get('alerts', {}).get('quiet_hours_end', 7) # 7 AM
        
        # Logging Config
        self.log_file = config.get('alerts', {}).get('log_file', 'logs/alerts.csv')
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
            
        logger.info("AlertManager initialized.")

    def add_channel(self, channel: Any):
        """
        Register a new notification channel.
        
        Args:
            channel: An object with a send_alert(title, message, level) method
        """
        self.channels.append(channel)
        logger.info(f"Added alert channel: {channel.__class__.__name__}")

    def check_schedule(self, level: str) -> bool:
        """
        Check if an alert should be sent based on the current schedule.
        
        Args:
            level: Alert severity
            
        Returns:
            True if alert is allowed, False otherwise
        """
        if not self.scheduling_enabled:
            return True
            
        # Critical alerts always bypass schedule
        if level == 'CRITICAL':
            return True
            
        now = datetime.datetime.now()
        current_hour = now.hour
        
        # Check Quiet Hours
        # Case 1: Start < End (e.g., 1 AM to 5 AM)
        if self.quiet_hours_start < self.quiet_hours_end:
            if self.quiet_hours_start <= current_hour < self.quiet_hours_end:
                return False
        # Case 2: Start > End (e.g., 10 PM to 7 AM) - Spans midnight
        else:
            if current_hour >= self.quiet_hours_start or current_hour < self.quiet_hours_end:
                return False
                
        return True

    def log_alert(self, timestamp: datetime.datetime, title: str, message: str, level: str):
        """
        Log alert to CSV file.
        """
        try:
            # Check if file exists to write header
            file_exists = os.path.exists(self.log_file)
            
            with open(self.log_file, 'a', encoding='utf-8') as f:
                if not file_exists:
                    f.write("timestamp,level,title,message\n")
                
                # Simple CSV escaping
                clean_title = title.replace(',', ' ').replace('\n', ' ')
                clean_message = message.replace(',', ' ').replace('\n', ' ')
                
                f.write(f"{timestamp},{level},{clean_title},{clean_message}\n")
        except Exception as e:
            logger.error(f"Failed to log alert: {e}")

    def get_alert_history(self, limit: int = 100) -> pd.DataFrame:
        """
        Retrieve recent alert history.
        
        Args:
            limit: Max number of alerts to return
            
        Returns:
            DataFrame containing alert history
        """
        if not os.path.exists(self.log_file):
            return pd.DataFrame(columns=['timestamp', 'level', 'title', 'message'])
            
        try:
            df = pd.read_csv(self.log_file)
            return df.tail(limit)
        except Exception as e:
            logger.error(f"Failed to read alert history: {e}")
            return pd.DataFrame()

    def send_alert(self, title: str, message: str, level: str = 'INFO', key: Optional[str] = None):
        """
        Dispatch an alert to all registered channels.
        
        Args:
            title: Alert title
            message: Alert body
            level: Alert severity (INFO, WARNING, ERROR, CRITICAL)
            key: Unique identifier for throttling (e.g., 'BTC/USDT-RSI-High')
        """
        import time
        
        # Check Schedule
        if not self.check_schedule(level):
            logger.info(f"Alert suppressed by schedule: {title}")
            return

        # Check Throttling
        if key:
            current_time = time.time()
            last_time = self.last_alert_times.get(key, 0.0)
            
            if current_time - last_time < self.throttle_interval:
                logger.info(f"Alert throttled: {key} (Last sent: {last_time})")
                return
                
            self.last_alert_times[key] = current_time

        logger.info(f"Dispatching Alert [{level}]: {title} - {message}")
        
        # Log the alert
        self.log_alert(datetime.datetime.now(), title, message, level)
        
        for channel in self.channels:
            try:
                channel.send_alert(title, message, level)
            except Exception as e:
                logger.error(f"Failed to send alert via {channel.__class__.__name__}: {e}")
