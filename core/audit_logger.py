"""
Audit Logger
Singleton logger for global audit trail access with async support.
"""

import logging
from typing import Optional, Dict, Any
from core.audit_event import AuditEvent, AuditEventType
from core.audit_storage import AuditStorage
import threading

logger = logging.getLogger(__name__)


class AuditLogger:
    """
    Singleton audit logger for system-wide audit trail.
    Thread-safe implementation with async logging support.
    """
    
    _instance = None
    _lock = threading.Lock()
    
    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            with cls._lock:
                if not cls._instance:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self, db_path: str = "data/audit_trail.db"):
        # Only initialize once
        if not hasattr(self, '_initialized'):
            self.storage = AuditStorage(db_path)
            self._initialized = True
            self._current_user = None
            self._current_session = None
            logger.info("AuditLogger initialized")
    
    def set_context(self, user_id: Optional[str] = None, session_id: Optional[str] = None):
        """Set current user and session context"""
        self._current_user = user_id
        self._current_session = session_id
    
    def log(self, event: AuditEvent) -> int:
        """
        Log an audit event.
        Auto-fills user_id and session_id from context if not provided.
        Returns event ID.
        """
        # Auto-fill context if not provided
        if event.user_id is None and self._current_user:
            event.user_id = self._current_user
        if event.session_id is None and self._current_session:
            event.session_id = self._current_session
        
        try:
            event_id = self.storage.append(event)
            return event_id
        except Exception as e:
            logger.error(f"Failed to log audit event: {e}")
            # Don't raise - audit logging should never break the main flow
            return -1
    
    # Convenience methods for common events
    
    def log_trade_signal(
        self,
        signal_type: str,
        symbol: str,
        price: float,
        confidence: float,
        reason: str
    ) -> int:
        """Log a trade signal generation"""
        from core.audit_event import create_trade_signal_event
        event = create_trade_signal_event(signal_type, symbol, price, confidence, reason)
        return self.log(event)
    
    def log_trade_executed(
        self,
        order_id: str,
        symbol: str,
        side: str,
        quantity: float,
        price: float
    ) -> int:
        """Log a trade execution"""
        from core.audit_event import create_trade_executed_event
        event = create_trade_executed_event(order_id, symbol, side, quantity, price)
        return self.log(event)
    
    def log_risk_limit(
        self,
        limit_type: str,
        current_value: float,
        limit_value: float,
        action_taken: str
    ) -> int:
        """Log a risk limit hit"""
        from core.audit_event import create_risk_limit_event
        event = create_risk_limit_event(limit_type, current_value, limit_value, action_taken)
        return self.log(event)
    
    def log_system_start(self, details: Dict[str, Any]) -> int:
        """Log system start"""
        event = AuditEvent(
            event_type=AuditEventType.SYSTEM_START,
            action="system_started",
            entity_type="system",
            details=details
        )
        return self.log(event)
    
    def log_system_stop(self, details: Dict[str, Any]) -> int:
        """Log system stop"""
        event = AuditEvent(
            event_type=AuditEventType.SYSTEM_STOP,
            action="system_stopped",
            entity_type="system",
            details=details
        )
        return self.log(event)
    
    def log_error(self, error_type: str, error_message: str, context: Dict[str, Any]) -> int:
        """Log a system error"""
        event = AuditEvent(
            event_type=AuditEventType.SYSTEM_ERROR,
            action=f"error_{error_type}",
            entity_type="error",
            details={
                'error_type': error_type,
                'error_message': error_message
            },
            context=context
        )
        return self.log(event)
    
    def log_override(
        self,
        override_type: str,
        original_value: Any,
        new_value: Any,
        reason: str,
        user_id: str
    ) -> int:
        """Log a manual override"""
        from core.audit_event import create_override_event
        event = create_override_event(override_type, original_value, new_value, reason, user_id)
        return self.log(event)
    
    def log_config_change(
        self,
        config_key: str,
        old_value: Any,
        new_value: Any,
        user_id: Optional[str] = None
    ) -> int:
        """Log a configuration change"""
        event = AuditEvent(
            event_type=AuditEventType.CONFIG_CHANGED,
            action=f"config_changed_{config_key}",
            entity_type="config",
            entity_id=config_key,
            details={
                'config_key': config_key,
                'old_value': old_value,
                'new_value': new_value
            },
            user_id=user_id
        )
        return self.log(event)
    
    def get_count(self) -> int:
        """Get total number of audit events"""
        return self.storage.get_count()


# Global singleton instance
_audit_logger = None


def get_audit_logger(db_path: str = "data/audit_trail.db") -> AuditLogger:
    """Get the global audit logger instance"""
    global _audit_logger
    if _audit_logger is None:
        _audit_logger = AuditLogger(db_path)
    return _audit_logger
