"""
Disaster Recovery & Backups - Step 103
Automated backup and recovery procedures.
"""

import os
import shutil
import sqlite3
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Optional

logger = logging.getLogger(__name__)


class BackupManager:
    """
    Automated backup and recovery system.
    Backs up databases, config files, and model artifacts.
    """
    
    def __init__(self, backup_dir: str = "backups"):
        self.backup_dir = backup_dir
        self._ensure_directory()
        logger.info(f"BackupManager initialized: {backup_dir}")
    
    def _ensure_directory(self):
        """Create backup directory"""
        Path(self.backup_dir).mkdir(parents=True, exist_ok=True)
    
    def backup_database(self, db_path: str, name: str = "market_data") -> str:
        """Backup a SQLite database"""
        if not os.path.exists(db_path):
            logger.warning(f"Database not found: {db_path}")
            return ""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(self.backup_dir, f"{name}_{timestamp}.db")
        
        try:
            # Use SQLite backup API for safe backup
            src_conn = sqlite3.connect(db_path)
            dst_conn = sqlite3.connect(backup_path)
            
            src_conn.backup(dst_conn)
            
            src_conn.close()
            dst_conn.close()
            
            logger.info(f"Database backed up: {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Database backup failed: {e}")
            return ""
    
    def backup_config(self, config_path: str) -> str:
        """Backup configuration file"""
        if not os.path.exists(config_path):
            logger.warning(f"Config not found: {config_path}")
            return ""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = os.path.join(self.backup_dir, f"config_{timestamp}.ini")
        
        try:
            shutil.copy2(config_path, backup_path)
            logger.info(f"Config backed up: {backup_path}")
            return backup_path
        except Exception as e:
            logger.error(f"Config backup failed: {e}")
            return ""
    
    def backup_all(self) -> dict:
        """Backup all critical data"""
        results = {}
        
        # Backup databases
        db_paths = [
            ("data/market_data.db", "market_data"),
            ("data/audit_trail.db", "audit_trail"),
            ("data/live_market_data.db", "live_data")
        ]
        
        for db_path, name in db_paths:
            if os.path.exists(db_path):
                results[name] = self.backup_database(db_path, name)
        
        # Backup config
        if os.path.exists("config.ini"):
            results['config'] = self.backup_config("config.ini")
        
        logger.info(f"Full backup complete: {len(results)} items")
        return results
    
    def restore_database(self, backup_path: str, target_path: str) -> bool:
        """Restore database from backup"""
        if not os.path.exists(backup_path):
            logger.error(f"Backup not found: {backup_path}")
            return False
        
        try:
            shutil.copy2(backup_path, target_path)
            logger.info(f"Database restored: {target_path}")
            return True
        except Exception as e:
            logger.error(f"Database restore failed: {e}")
            return False
    
    def list_backups(self) -> List[str]:
        """List all available backups"""
        if not os.path.exists(self.backup_dir):
            return []
        
        backups = []
        for file in os.listdir(self.backup_dir):
            if file.endswith(('.db', '.ini', '.json')):
                backups.append(file)
        
        return sorted(backups, reverse=True)  # Newest first
    
    def cleanup_old_backups(self, keep_count: int = 10):
        """Remove old backups, keeping only the most recent"""
        backups = self.list_backups()
        
        if len(backups) <= keep_count:
            return
        
        to_remove = backups[keep_count:]
        for backup in to_remove:
            try:
                os.remove(os.path.join(self.backup_dir, backup))
                logger.info(f"Removed old backup: {backup}")
            except Exception as e:
                logger.error(f"Failed to remove backup {backup}: {e}")


# Global instance
_backup_manager = None


def get_backup_manager() -> BackupManager:
    """Get global backup manager instance"""
    global _backup_manager
    if _backup_manager is None:
        _backup_manager = BackupManager()
    return _backup_manager
