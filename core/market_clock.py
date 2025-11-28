"""
TDSS 3.0 Market Clock
Handles market sessions, holidays, and maintenance windows.
"""

import datetime
import pytz
from enum import Enum
import logging

logger = logging.getLogger(__name__)

class MarketStatus(Enum):
    OPEN = "open"
    CLOSED = "closed"
    PRE_MARKET = "pre_market"
    POST_MARKET = "post_market"
    MAINTENANCE = "maintenance"
    HOLIDAY = "holiday"

class MarketClock:
    """
    Tracks market hours for different asset classes.
    Default timezone: UTC.
    """
    
    def __init__(self, asset_class="CRYPTO", timezone="UTC"):
        self.asset_class = asset_class
        self.timezone = pytz.timezone(timezone)
        self.maintenance_windows = []  # List of (start_dt, end_dt)
        
    def add_maintenance_window(self, start_dt: datetime.datetime, end_dt: datetime.datetime):
        """Register a scheduled maintenance."""
        # Ensure timezone awareness
        if start_dt.tzinfo is None:
            start_dt = start_dt.replace(tzinfo=datetime.timezone.utc)
        if end_dt.tzinfo is None:
            end_dt = end_dt.replace(tzinfo=datetime.timezone.utc)
            
        self.maintenance_windows.append((start_dt, end_dt))
        logger.info(f"Scheduled maintenance: {start_dt} to {end_dt}")

    def get_status(self) -> MarketStatus:
        """Get current market status."""
        now = datetime.datetime.now(datetime.timezone.utc)
        
        # 1. Check Maintenance
        for start, end in self.maintenance_windows:
            if start <= now <= end:
                return MarketStatus.MAINTENANCE
        
        # 2. Asset Specific Logic
        if self.asset_class == "CRYPTO":
            return MarketStatus.OPEN  # 24/7
            
        elif self.asset_class == "FOREX":
            # Closed weekends (Fri 22:00 UTC to Sun 22:00 UTC approx)
            weekday = now.weekday() # Mon=0, Sun=6
            if weekday == 5: # Saturday
                return MarketStatus.CLOSED
            if weekday == 4 and now.hour >= 22: # Friday late
                return MarketStatus.CLOSED
            if weekday == 6 and now.hour < 22: # Sunday early
                return MarketStatus.CLOSED
            return MarketStatus.OPEN
            
        elif self.asset_class == "STOCKS_US":
            # Simple NY Session: 9:30 - 16:00 ET
            ny_tz = pytz.timezone('America/New_York')
            now_ny = now.astimezone(ny_tz)
            
            if now_ny.weekday() >= 5: # Weekend
                return MarketStatus.CLOSED
                
            market_open = now_ny.replace(hour=9, minute=30, second=0, microsecond=0)
            market_close = now_ny.replace(hour=16, minute=0, second=0, microsecond=0)
            
            if market_open <= now_ny <= market_close:
                return MarketStatus.OPEN
            elif now_ny < market_open:
                return MarketStatus.PRE_MARKET
            else:
                return MarketStatus.CLOSED
                
        return MarketStatus.OPEN

    def is_open(self) -> bool:
        """Simple boolean check."""
        return self.get_status() == MarketStatus.OPEN

    def time_until_open(self) -> datetime.timedelta:
        """Calculate time until next open (simplified)."""
        if self.is_open():
            return datetime.timedelta(0)
        # TODO: Implement complex next-open logic
        return datetime.timedelta(hours=1) # Placeholder
