"""
Audit Event Definitions
Defines all audit event types and data structures for the audit trail system.
"""

from enum import Enum
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
from datetime import datetime
import hashlib
import json


class AuditEventType(Enum):
    """All possible audit event types"""
    # Trading Events
    TRADE_SIGNAL = "trade_signal"
    TRADE_EXECUTED = "trade_executed"
    TRADE_FILLED = "trade_filled"
    TRADE_CANCELLED = "trade_cancelled"
    TRADE_REJECTED = "trade_rejected"
    
    # Risk Events
    RISK_LIMIT_HIT = "risk_limit_hit"
    RISK_WARNING = "risk_warning"
    POSITION_CLOSED = "position_closed"
    
    # System Events
    SYSTEM_START = "system_start"
    SYSTEM_STOP = "system_stop"
    SYSTEM_ERROR = "system_error"
    SYSTEM_RECOVERY = "system_recovery"
    
    # Configuration Events
    CONFIG_CHANGED = "config_changed"
    STRATEGY_UPDATED = "strategy_updated"
    
    # User Events
    USER_LOGIN = "user_login"
    USER_LOGOUT = "user_logout"
    USER_ACTION = "user_action"
    
    # Override Events
    OVERRIDE_APPLIED = "override_applied"
    MANUAL_INTERVENTION = "manual_intervention"
    
    # Data Events
    DATA_QUALITY_ISSUE = "data_quality_issue"
    DATA_GAP_DETECTED = "data_gap_detected"
    
    # Alert Events
    ALERT_TRIGGERED = "alert_triggered"
    ALERT_RESOLVED = "alert_resolved"


@dataclass
class AuditEvent:
    """
    Immutable audit event data structure.
    All fields are required except user_id and session_id.
    """
    event_type: AuditEventType
    action: str
    details: Dict[str, Any]
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    user_id: Optional[str] = None
    session_id: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    timestamp: Optional[int] = None
    checksum: Optional[str] = None
    
    def __post_init__(self):
        """Auto-generate timestamp and checksum if not provided"""
        if self.timestamp is None:
            self.timestamp = int(datetime.now().timestamp() * 1000)
        
        if self.checksum is None:
            self.checksum = self._calculate_checksum()
    
    def _calculate_checksum(self) -> str:
        """Calculate SHA256 checksum for integrity verification"""
        data = {
            'timestamp': self.timestamp,
            'event_type': self.event_type.value,
            'action': self.action,
            'entity_type': self.entity_type,
            'entity_id': self.entity_id,
            'user_id': self.user_id,
            'session_id': self.session_id,
            'details': self.details,
            'context': self.context
        }
        
        # Sort keys for consistent hashing
        json_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(json_str.encode()).hexdigest()
    
    def verify_integrity(self) -> bool:
        """Verify event integrity using checksum"""
        expected_checksum = self._calculate_checksum()
        return self.checksum == expected_checksum
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage"""
        data = asdict(self)
        data['event_type'] = self.event_type.value
        data['details'] = json.dumps(self.details)
        if self.context:
            data['context'] = json.dumps(self.context)
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AuditEvent':
        """Reconstruct from dictionary"""
        data = data.copy()
        data['event_type'] = AuditEventType(data['event_type'])
        data['details'] = json.loads(data['details']) if isinstance(data['details'], str) else data['details']
        if data.get('context'):
            data['context'] = json.loads(data['context']) if isinstance(data['context'], str) else data['context']
        return cls(**data)
    
    def __repr__(self) -> str:
        return f"AuditEvent({self.event_type.value}, {self.action}, {self.timestamp})"


# Helper functions for creating common audit events

def create_trade_signal_event(
    signal_type: str,
    symbol: str,
    price: float,
    confidence: float,
    reason: str,
    user_id: Optional[str] = None
) -> AuditEvent:
    """Create a trade signal audit event"""
    return AuditEvent(
        event_type=AuditEventType.TRADE_SIGNAL,
        action=f"signal_generated_{signal_type}",
        entity_type="signal",
        entity_id=f"{symbol}_{int(datetime.now().timestamp())}",
        details={
            'signal_type': signal_type,
            'symbol': symbol,
            'price': price,
            'confidence': confidence,
            'reason': reason
        },
        user_id=user_id
    )


def create_trade_executed_event(
    order_id: str,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    user_id: Optional[str] = None
) -> AuditEvent:
    """Create a trade executed audit event"""
    return AuditEvent(
        event_type=AuditEventType.TRADE_EXECUTED,
        action=f"order_placed_{side}",
        entity_type="order",
        entity_id=order_id,
        details={
            'symbol': symbol,
            'side': side,
            'quantity': quantity,
            'price': price,
            'order_id': order_id
        },
        user_id=user_id
    )


def create_risk_limit_event(
    limit_type: str,
    current_value: float,
    limit_value: float,
    action_taken: str,
    user_id: Optional[str] = None
) -> AuditEvent:
    """Create a risk limit hit audit event"""
    return AuditEvent(
        event_type=AuditEventType.RISK_LIMIT_HIT,
        action=f"risk_limit_{limit_type}",
        entity_type="risk",
        details={
            'limit_type': limit_type,
            'current_value': current_value,
            'limit_value': limit_value,
            'action_taken': action_taken
        },
        user_id=user_id
    )


def create_system_event(
    event_type: AuditEventType,
    action: str,
    details: Dict[str, Any],
    user_id: Optional[str] = None
) -> AuditEvent:
    """Create a generic system audit event"""
    return AuditEvent(
        event_type=event_type,
        action=action,
        entity_type="system",
        details=details,
        user_id=user_id
    )


def create_override_event(
    override_type: str,
    original_value: Any,
    new_value: Any,
    reason: str,
    user_id: str
) -> AuditEvent:
    """Create a manual override audit event"""
    return AuditEvent(
        event_type=AuditEventType.OVERRIDE_APPLIED,
        action=f"override_{override_type}",
        entity_type="override",
        details={
            'override_type': override_type,
            'original_value': original_value,
            'new_value': new_value,
            'reason': reason
        },
        user_id=user_id
    )
