"""
Audit Query Interface
Provides filtering, pagination, and export functionality for audit events.
"""

import sqlite3
import logging
import csv
import json
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from core.audit_event import AuditEvent, AuditEventType
from core.audit_storage import AuditStorage

logger = logging.getLogger(__name__)


class AuditQuery:
    """
    Query interface for audit trail with filtering and export capabilities.
    """
    
    def __init__(self, storage: AuditStorage):
        self.storage = storage
    
    def query(
        self,
        event_types: Optional[List[AuditEventType]] = None,
        user_id: Optional[str] = None,
        entity_type: Optional[str] = None,
        entity_id: Optional[str] = None,
        action: Optional[str] = None,
        start_time: Optional[int] = None,
        end_time: Optional[int] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[AuditEvent]:
        """
        Query audit events with filtering.
        
        Args:
            event_types: Filter by event types
            user_id: Filter by user
            entity_type: Filter by entity type
            entity_id: Filter by entity ID
            action: Filter by action (partial match)
            start_time: Start timestamp (ms)
            end_time: End timestamp (ms)
            limit: Maximum results
            offset: Pagination offset
        
        Returns:
            List of matching audit events
        """
        try:
            with sqlite3.connect(self.storage.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                # Build query
                query = "SELECT * FROM audit_events WHERE 1=1"
                params = []
                
                if event_types:
                    placeholders = ','.join('?' * len(event_types))
                    query += f" AND event_type IN ({placeholders})"
                    params.extend([et.value for et in event_types])
                
                if user_id:
                    query += " AND user_id = ?"
                    params.append(user_id)
                
                if entity_type:
                    query += " AND entity_type = ?"
                    params.append(entity_type)
                
                if entity_id:
                    query += " AND entity_id = ?"
                    params.append(entity_id)
                
                if action:
                    query += " AND action LIKE ?"
                    params.append(f"%{action}%")
                
                if start_time:
                    query += " AND timestamp >= ?"
                    params.append(start_time)
                
                if end_time:
                    query += " AND timestamp <= ?"
                    params.append(end_time)
                
                # Order by timestamp descending (newest first)
                query += " ORDER BY timestamp DESC"
                
                # Pagination
                query += " LIMIT ? OFFSET ?"
                params.extend([limit, offset])
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                
                events = [self.storage._row_to_event(dict(row)) for row in rows]
                logger.debug(f"Query returned {len(events)} events")
                return events
                
        except Exception as e:
            logger.error(f"Query failed: {e}")
            return []
    
    def query_by_time_range(
        self,
        hours: Optional[int] = None,
        days: Optional[int] = None,
        limit: int = 100
    ) -> List[AuditEvent]:
        """Query events from the last N hours or days"""
        now = int(datetime.now().timestamp() * 1000)
        
        if hours:
            start_time = now - (hours * 3600 * 1000)
        elif days:
            start_time = now - (days * 24 * 3600 * 1000)
        else:
            start_time = now - (24 * 3600 * 1000)  # Default: last 24 hours
        
        return self.query(start_time=start_time, end_time=now, limit=limit)
    
    def query_by_user(self, user_id: str, limit: int = 100) -> List[AuditEvent]:
        """Query all events for a specific user"""
        return self.query(user_id=user_id, limit=limit)
    
    def query_by_entity(
        self,
        entity_type: str,
        entity_id: Optional[str] = None,
        limit: int = 100
    ) -> List[AuditEvent]:
        """Query events for a specific entity"""
        return self.query(entity_type=entity_type, entity_id=entity_id, limit=limit)
    
    def query_trades(self, limit: int = 100) -> List[AuditEvent]:
        """Query all trade-related events"""
        trade_types = [
            AuditEventType.TRADE_SIGNAL,
            AuditEventType.TRADE_EXECUTED,
            AuditEventType.TRADE_FILLED,
            AuditEventType.TRADE_CANCELLED
        ]
        return self.query(event_types=trade_types, limit=limit)
    
    def query_errors(self, limit: int = 100) -> List[AuditEvent]:
        """Query all error events"""
        return self.query(event_types=[AuditEventType.SYSTEM_ERROR], limit=limit)
    
    def query_overrides(self, limit: int = 100) -> List[AuditEvent]:
        """Query all manual override events"""
        override_types = [
            AuditEventType.OVERRIDE_APPLIED,
            AuditEventType.MANUAL_INTERVENTION
        ]
        return self.query(event_types=override_types, limit=limit)
    
    def export_to_json(
        self,
        filepath: str,
        **query_params
    ) -> int:
        """
        Export query results to JSON file.
        Returns number of events exported.
        """
        try:
            events = self.query(**query_params)
            
            data = []
            for event in events:
                event_dict = event.to_dict()
                # Convert timestamp to ISO format for readability
                event_dict['timestamp_iso'] = datetime.fromtimestamp(
                    event.timestamp / 1000
                ).isoformat()
                data.append(event_dict)
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Exported {len(events)} events to {filepath}")
            return len(events)
            
        except Exception as e:
            logger.error(f"Export to JSON failed: {e}")
            return 0
    
    def export_to_csv(
        self,
        filepath: str,
        **query_params
    ) -> int:
        """
        Export query results to CSV file.
        Returns number of events exported.
        """
        try:
            events = self.query(**query_params)
            
            if not events:
                return 0
            
            with open(filepath, 'w', newline='') as f:
                writer = csv.writer(f)
                
                # Header
                writer.writerow([
                    'Timestamp', 'Event Type', 'Action', 'User ID',
                    'Entity Type', 'Entity ID', 'Details', 'Checksum'
                ])
                
                # Data
                for event in events:
                    timestamp_iso = datetime.fromtimestamp(
                        event.timestamp / 1000
                    ).isoformat()
                    
                    writer.writerow([
                        timestamp_iso,
                        event.event_type.value,
                        event.action,
                        event.user_id or '',
                        event.entity_type or '',
                        event.entity_id or '',
                        json.dumps(event.details),
                        event.checksum
                    ])
            
            logger.info(f"Exported {len(events)} events to {filepath}")
            return len(events)
            
        except Exception as e:
            logger.error(f"Export to CSV failed: {e}")
            return 0
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get audit trail statistics"""
        try:
            with sqlite3.connect(self.storage.db_path) as conn:
                cursor = conn.cursor()
                
                # Total events
                cursor.execute("SELECT COUNT(*) FROM audit_events")
                total = cursor.fetchone()[0]
                
                # Events by type
                cursor.execute("""
                    SELECT event_type, COUNT(*) as count
                    FROM audit_events
                    GROUP BY event_type
                    ORDER BY count DESC
                """)
                by_type = {row[0]: row[1] for row in cursor.fetchall()}
                
                # Events by user
                cursor.execute("""
                    SELECT user_id, COUNT(*) as count
                    FROM audit_events
                    WHERE user_id IS NOT NULL
                    GROUP BY user_id
                    ORDER BY count DESC
                    LIMIT 10
                """)
                by_user = {row[0]: row[1] for row in cursor.fetchall()}
                
                # Time range
                cursor.execute("""
                    SELECT MIN(timestamp), MAX(timestamp)
                    FROM audit_events
                """)
                min_ts, max_ts = cursor.fetchone()
                
                return {
                    'total_events': total,
                    'events_by_type': by_type,
                    'top_users': by_user,
                    'earliest_event': datetime.fromtimestamp(min_ts / 1000).isoformat() if min_ts else None,
                    'latest_event': datetime.fromtimestamp(max_ts / 1000).isoformat() if max_ts else None
                }
                
        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            return {}
