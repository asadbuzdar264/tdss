import logging
import sys
import platform

logger = logging.getLogger("Antigravity.Alerts.Desktop")

class DesktopAlertChannel:
    """
    Alert channel for sending local desktop notifications.
    """
    def __init__(self, app_name: str = "Antigravity Trading"):
        """
        Initialize Desktop channel.
        
        Args:
            app_name: Name of the application to display in notifications
        """
        self.app_name = app_name

    def send_alert(self, title: str, message: str, level: str = 'INFO'):
        """
        Send a desktop notification.
        
        Args:
            title: Alert title
            message: Alert body
            level: Alert severity
        """
        full_title = f"[{level}] {title}"
        
        # Try plyer first (cross-platform)
        try:
            from plyer import notification
            notification.notify(
                title=full_title,
                message=message,
                app_name=self.app_name,
                timeout=10
            )
            logger.debug(f"Desktop alert sent via plyer: {title}")
            return
        except ImportError:
            pass
        except Exception as e:
            logger.warning(f"Failed to send alert via plyer: {e}")

        # Fallback for Windows using ctypes
        if platform.system() == "Windows":
            try:
                import ctypes
                # MessageBoxW is a simple modal dialog, not a toast notification, 
                # but it's a guaranteed fallback on Windows.
                # However, blocking execution is bad for a trading bot.
                # So we might want to skip this or run in a thread if we really wanted a popup.
                # For now, let's just log that we couldn't send a native toast.
                logger.warning("Plyer not installed. Skipping desktop notification to avoid blocking MessageBox.")
                # ctypes.windll.user32.MessageBoxW(0, message, full_title, 0x40) # 0x40 = MB_ICONINFORMATION
            except Exception as e:
                logger.error(f"Failed to send alert via ctypes: {e}")
        else:
            logger.warning("Desktop notifications require 'plyer' package.")
