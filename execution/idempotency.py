"""
Order Idempotency & Exactly-Once Execution - Step 105
Prevent duplicate orders using client-side unique IDs.
"""

import uuid
import logging
from typing import Dict, Optional, Set
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class IdempotencyManager:
    """
    Ensures exactly-once order execution using client-side unique IDs.
    Prevents duplicate order submissions.
    """
    
    def __init__(self, ttl_hours: int = 24):
        self.order_ids: Dict[str, float] = {}  # client_order_id -> timestamp
        self.ttl_seconds = ttl_hours * 3600
        logger.info(f"IdempotencyManager initialized (TTL: {ttl_hours}h)")
    
    def generate_order_id(self, prefix: str = "ORD") -> str:
        """Generate unique client order ID"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        order_id = f"{prefix}_{timestamp}_{unique_id}"
        return order_id
    
    def register_order(self, client_order_id: str) -> bool:
        """
        Register an order ID.
        Returns True if registered successfully, False if duplicate.
        """
        # Cleanup expired IDs
        self._cleanup_expired()
        
        # Check if already exists
        if client_order_id in self.order_ids:
            logger.warning(f"Duplicate order ID detected: {client_order_id}")
            return False
        
        # Register new ID
        self.order_ids[client_order_id] = datetime.now().timestamp()
        logger.debug(f"Order ID registered: {client_order_id}")
        return True
    
    def is_duplicate(self, client_order_id: str) -> bool:
        """Check if order ID is a duplicate"""
        return client_order_id in self.order_ids
    
    def _cleanup_expired(self):
        """Remove expired order IDs"""
        now = datetime.now().timestamp()
        cutoff = now - self.ttl_seconds
        
        expired = [
            order_id for order_id, ts in self.order_ids.items()
            if ts < cutoff
        ]
        
        for order_id in expired:
            del self.order_ids[order_id]
        
        if expired:
            logger.debug(f"Cleaned up {len(expired)} expired order IDs")
    
    def get_active_count(self) -> int:
        """Get count of active order IDs"""
        self._cleanup_expired()
        return len(self.order_ids)


# Global instance
_idempotency_manager = None


def get_idempotency_manager() -> IdempotencyManager:
    """Get global idempotency manager instance"""
    global _idempotency_manager
    if _idempotency_manager is None:
        _idempotency_manager = IdempotencyManager()
    return _idempotency_manager
