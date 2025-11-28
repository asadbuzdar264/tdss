"""
Audit Storage Backend
Implements immutable append-only storage for audit events using SQLite with WAL mode.
"""

import sqlite3
import json
import logging
from typing import List, Optional, Dict, Any
from pathlib import Path
from core.audit_event import AuditEvent

logger = logging.getLogger(__name__)


class AuditStorage:
    """
    Immutable audit event storage using SQLite.
    Features:
    - Append-only mode (no updates/deletes)
    - Write-Ahead Logging (WAL) for crash safety
    - Automatic schema creation
    - Integrity verification
    """
    
    def __init__(self, db_path: str = "data/audit_trail.db"):
        self.db_path = db_path
        self._ensure_directory()
        self._init_database()
        logger.info(f"AuditStorage initialized: {db_path}")
    
    def _ensure_directory(self):
        """Create data directory if it doesn't exist"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
    
    def _init_database(self):
        """Initialize database schema with WAL mode"""
        with sqlite3.connect(self.db_path) as conn:
            # Enable WAL mode for better concurrency and crash safety
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA synchronous=NORMAL")
            
            # Create audit events table
            conn.execute("""
                CREATE TABLE IF NOT EXISTS audit_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp INTEGER NOT NULL,
                    event_type TEXT NOT NULL,
                    user_id TEXT,
                    session_id TEXT,
                    entity_type TEXT,
                    entity_id TEXT,
                    action TEXT NOT NULL,
                    details TEXT NOT NULL,
                    context TEXT,
                    checksum TEXT NOT NULL,
                    created_at INTEGER NOT NULL DEFAULT (strftime('%s', 'now') * 1000)
                )
            """)
            
            # Create indexes for efficient querying
            conn.execute("CREATE INDEX IF NOT EXISTS idx_timestamp ON audit_events(timestamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_event_type ON audit_events(event_type)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_user_id ON audit_events(user_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_entity ON audit_events(entity_type, entity_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_action ON audit_events(action)")
            
            conn.commit()
            logger.info("Audit database schema initialized")
    
    def append(self, event: AuditEvent) -> int:
        """
        Append an audit event to the log.
        Returns the event ID.
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                event_dict = event.to_dict()
                
                # Serialize dict/list fields to JSON string
                details = event_dict['details']
                if isinstance(details, (dict, list)):
                    details = json.dumps(details)
                    
                context = event_dict.get('context')
                if isinstance(context, (dict, list)):
                    context = json.dumps(context)
                
                cursor.execute("""
                    INSERT INTO audit_events (
                        timestamp, event_type, user_id, session_id,
                        entity_type, entity_id, action, details, context, checksum
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    event_dict['timestamp'],
                    event_dict['event_type'],
                    event_dict.get('user_id'),
                    event_dict.get('session_id'),
                    event_dict.get('entity_type'),
                    event_dict.get('entity_id'),
                    event_dict['action'],
                    details,
                    context,
                    event_dict['checksum']
                ))
                
                event_id = cursor.lastrowid
                conn.commit()
                
                logger.debug(f"Audit event appended: {event.event_type.value} (ID: {event_id})")
                return event_id
                
        except Exception as e:
            logger.error(f"Failed to append audit event: {e}")
            raise
    
    def append_batch(self, events: List[AuditEvent]) -> List[int]:
        """Append multiple events in a single transaction"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                event_ids = []
                
                for event in events:
                    event_dict = event.to_dict()
                    
                    # Serialize dict/list fields to JSON string
                    details = event_dict['details']
                    if isinstance(details, (dict, list)):
                        details = json.dumps(details)
                        
                    context = event_dict.get('context')
                    if isinstance(context, (dict, list)):
                        context = json.dumps(context)
                    
                    cursor.execute("""
                        INSERT INTO audit_events (
                            timestamp, event_type, user_id, session_id,
                            entity_type, entity_id, action, details, context, checksum
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (
                        event_dict['timestamp'],
                        event_dict['event_type'],
                        event_dict.get('user_id'),
                        event_dict.get('session_id'),
                        event_dict.get('entity_type'),
                        event_dict.get('entity_id'),
                        event_dict['action'],
                        details,
                        context,
                        event_dict['checksum']
                    ))
                    
                    event_ids.append(cursor.lastrowid)
                
                conn.commit()
                logger.info(f"Batch appended {len(events)} audit events")
                return event_ids
                
        except Exception as e:
            logger.error(f"Failed to append batch: {e}")
            raise
    
    def get_by_id(self, event_id: int) -> Optional[AuditEvent]:
        """Retrieve a single event by ID"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT * FROM audit_events WHERE id = ?
                """, (event_id,))
                
                row = cursor.fetchone()
                if row:
                    return self._row_to_event(dict(row))
                return None
                
        except Exception as e:
            logger.error(f"Failed to get event {event_id}: {e}")
            return None
    
    def verify_integrity(self, event_id: int) -> bool:
        """Verify the integrity of a stored event"""
        event = self.get_by_id(event_id)
        if event:
            return event.verify_integrity()
        return False
    
    def get_count(self) -> int:
        """Get total number of audit events"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM audit_events")
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Failed to get count: {e}")
            return 0
    
    def _row_to_event(self, row: Dict[str, Any]) -> AuditEvent:
        """Convert database row to AuditEvent"""
        return AuditEvent.from_dict({
            'timestamp': row['timestamp'],
            'event_type': row['event_type'],
            'user_id': row['user_id'],
            'session_id': row['session_id'],
            'entity_type': row['entity_type'],
            'entity_id': row['entity_id'],
            'action': row['action'],
            'details': row['details'],
            'context': row['context'],
            'checksum': row['checksum']
        })
    
    def close(self):
        """Close database connection (cleanup)"""
        # SQLite connections are closed automatically with context manager
        logger.info("AuditStorage closed")
