"""
Exchange Rate Limits & Throttling - Step 106
Per-exchange rate limiting with backoff strategy.
"""

import time
import logging
from typing import Dict, Optional
from collections import deque
from datetime import datetime

logger = logging.getLogger(__name__)


class RateLimiter:
    """
    Token bucket rate limiter with backoff strategy.
    """
    
    def __init__(self, requests_per_second: float, burst_size: Optional[int] = None):
        self.rate = requests_per_second
        self.burst_size = burst_size or int(requests_per_second) # Default burst = 1 second worth
        self.tokens = float(self.burst_size)
        self.last_update = time.time()
        self.request_times = deque(maxlen=1000)
    
    def _refill_tokens(self):
        """Refill tokens based on elapsed time"""
        now = time.time()
        elapsed = now - self.last_update
        
        # Add tokens based on rate
        tokens_to_add = elapsed * self.rate
        self.tokens = min(self.burst_size, self.tokens + tokens_to_add)
        self.last_update = now
    
    def acquire(self, tokens: int = 1) -> bool:
        """
        Try to acquire tokens.
        Returns True if successful, False if rate limited.
        """
        self._refill_tokens()
        
        if self.tokens >= tokens:
            self.tokens -= tokens
            self.request_times.append(time.time())
            return True
        
        # If not enough tokens, return False immediately
        return False
        
        return False
    
    def wait_and_acquire(self, tokens: int = 1, max_wait: float = 5.0) -> bool:
        """
        Wait for tokens to become available.
        Returns True if acquired, False if timeout.
        """
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            if self.acquire(tokens):
                return True
            
            # Calculate wait time
            self._refill_tokens()
            tokens_needed = tokens - self.tokens
            wait_time = tokens_needed / self.rate
            
            if wait_time > 0:
                time.sleep(min(wait_time, 0.1))  # Sleep in small increments
        
        return False
    
    def get_current_rate(self) -> float:
        """Get current request rate (requests/second)"""
        if not self.request_times:
            return 0.0
        
        now = time.time()
        recent = [t for t in self.request_times if now - t < 1.0]
        return len(recent)


class ExchangeRateLimitManager:
    """
    Manages rate limits for multiple exchanges with backoff strategies.
    """
    
    def __init__(self):
        self.limiters: Dict[str, RateLimiter] = {}
        self.backoff_delays: Dict[str, float] = {}
        self.error_counts: Dict[str, int] = {}
        
        # Default rate limits (requests per second)
        self.default_limits = {
            'binance': 10.0,
            'binance_testnet': 10.0,
            'coinbase': 5.0,
            'kraken': 3.0
        }
        
        self._initialize_limiters()
        logger.info("ExchangeRateLimitManager initialized")
    
    def _initialize_limiters(self):
        """Initialize rate limiters for each exchange"""
        for exchange, rate in self.default_limits.items():
            self.limiters[exchange] = RateLimiter(rate)
            self.backoff_delays[exchange] = 0.0
            self.error_counts[exchange] = 0
    
    def acquire(self, exchange: str, wait: bool = True) -> bool:
        """
        Acquire permission to make a request to exchange.
        
        Args:
            exchange: Exchange name
            wait: Whether to wait for rate limit
        
        Returns:
            True if permission granted, False if rate limited
        """
        if exchange not in self.limiters:
            logger.warning(f"Unknown exchange: {exchange}")
            return True  # Allow by default
        
        # Check backoff delay
        if self.backoff_delays[exchange] > 0:
            if time.time() < self.backoff_delays[exchange]:
                logger.debug(f"Exchange {exchange} in backoff")
                return False
            else:
                # Backoff expired
                self.backoff_delays[exchange] = 0.0
                self.error_counts[exchange] = 0
        
        # Try to acquire
        limiter = self.limiters[exchange]
        
        if wait:
            return limiter.wait_and_acquire()
        else:
            return limiter.acquire()
    
    def report_error(self, exchange: str, error_code: Optional[int] = None):
        """
        Report an error from exchange (e.g., 429 rate limit).
        Triggers exponential backoff.
        """
        if exchange not in self.error_counts:
            return
        
        self.error_counts[exchange] += 1
        error_count = self.error_counts[exchange]
        
        # Exponential backoff: 2^n seconds
        backoff_seconds = min(2 ** error_count, 60)  # Max 60 seconds
        self.backoff_delays[exchange] = time.time() + backoff_seconds
        
        logger.warning(
            f"Exchange {exchange} error (count: {error_count}). "
            f"Backing off for {backoff_seconds}s"
        )
    
    def reset_errors(self, exchange: str):
        """Reset error count for exchange"""
        if exchange in self.error_counts:
            self.error_counts[exchange] = 0
            self.backoff_delays[exchange] = 0.0
            logger.info(f"Reset errors for {exchange}")
    
    def get_status(self, exchange: str) -> Dict:
        """Get status for an exchange"""
        if exchange not in self.limiters:
            return {}
        
        limiter = self.limiters[exchange]
        
        return {
            'exchange': exchange,
            'rate_limit': limiter.rate,
            'current_rate': limiter.get_current_rate(),
            'tokens_available': limiter.tokens,
            'error_count': self.error_counts.get(exchange, 0),
            'in_backoff': self.backoff_delays.get(exchange, 0) > time.time()
        }


# Global instance
_rate_limit_manager = None


def get_rate_limit_manager() -> ExchangeRateLimitManager:
    """Get global rate limit manager instance"""
    global _rate_limit_manager
    if _rate_limit_manager is None:
        _rate_limit_manager = ExchangeRateLimitManager()
    return _rate_limit_manager
