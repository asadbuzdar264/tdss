"""
Exchange Failover & Reconciliation - Step 104
Order state reconciliation on exchange failure.
"""

import logging
from typing import Dict, List, Optional, Any
from enum import Enum
from dataclasses import dataclass
from datetime import datetime

logger = logging.getLogger(__name__)


class OrderStatus(Enum):
    """Order status states"""
    PENDING = "pending"
    SUBMITTED = "submitted"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"
    UNKNOWN = "unknown"


@dataclass
class OrderState:
    """Order state tracking"""
    order_id: str
    client_order_id: str
    symbol: str
    side: str
    quantity: float
    price: float
    status: OrderStatus
    filled_quantity: float = 0.0
    exchange: str = "binance"
    timestamp: float = 0.0
    last_update: float = 0.0


class ExchangeFailoverManager:
    """
    Manages exchange failover and order reconciliation.
    Detects failures and switches to backup exchange.
    """
    
    def __init__(self):
        self.primary_exchange = "binance"
        self.backup_exchange = "binance_testnet"
        self.current_exchange = self.primary_exchange
        self.order_states: Dict[str, OrderState] = {}
        self.failover_active = False
        logger.info("ExchangeFailoverManager initialized")
    
    def track_order(self, order_state: OrderState):
        """Track an order state"""
        self.order_states[order_state.client_order_id] = order_state
        logger.debug(f"Tracking order: {order_state.client_order_id}")
    
    def update_order_status(self, client_order_id: str, status: OrderStatus, filled_qty: float = 0.0):
        """Update order status"""
        if client_order_id in self.order_states:
            order = self.order_states[client_order_id]
            order.status = status
            order.filled_quantity = filled_qty
            order.last_update = datetime.now().timestamp()
            logger.info(f"Order updated: {client_order_id} -> {status.value}")
    
    def detect_exchange_failure(self, error_count: int, threshold: int = 3) -> bool:
        """Detect if exchange has failed"""
        return error_count >= threshold
    
    def trigger_failover(self):
        """Switch to backup exchange"""
        if self.failover_active:
            logger.warning("Failover already active")
            return
        
        logger.critical(f"Triggering failover: {self.primary_exchange} -> {self.backup_exchange}")
        self.current_exchange = self.backup_exchange
        self.failover_active = True
        
        # Reconcile pending orders
        self.reconcile_orders()
    
    def reconcile_orders(self):
        """Reconcile order states after failover"""
        pending_orders = [
            order for order in self.order_states.values()
            if order.status in [OrderStatus.PENDING, OrderStatus.SUBMITTED]
        ]
        
        logger.info(f"Reconciling {len(pending_orders)} pending orders")
        
        for order in pending_orders:
            # In real implementation, query exchange for order status
            # For now, mark as unknown
            order.status = OrderStatus.UNKNOWN
            logger.warning(f"Order needs reconciliation: {order.client_order_id}")
    
    def restore_primary(self):
        """Restore primary exchange"""
        if not self.failover_active:
            return
        
        logger.info(f"Restoring primary exchange: {self.primary_exchange}")
        self.current_exchange = self.primary_exchange
        self.failover_active = False
    
    def get_order_state(self, client_order_id: str) -> Optional[OrderState]:
        """Get order state"""
        return self.order_states.get(client_order_id)
    
    def get_pending_orders(self) -> List[OrderState]:
        """Get all pending orders"""
        return [
            order for order in self.order_states.values()
            if order.status in [OrderStatus.PENDING, OrderStatus.SUBMITTED]
        ]


# Global instance
_failover_manager = None


def get_failover_manager() -> ExchangeFailoverManager:
    """Get global failover manager instance"""
    global _failover_manager
    if _failover_manager is None:
        _failover_manager = ExchangeFailoverManager()
    return _failover_manager
