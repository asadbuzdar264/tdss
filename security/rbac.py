"""
RBAC - Role-Based Access Control - Step 101
Identity, access control, and role management.
"""

from enum import Enum
from typing import List, Set, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


class Permission(Enum):
    """System permissions"""
    # Trading permissions
    VIEW_TRADES = "view_trades"
    EXECUTE_TRADES = "execute_trades"
    CANCEL_TRADES = "cancel_trades"
    
    # Configuration permissions
    VIEW_CONFIG = "view_config"
    EDIT_CONFIG = "edit_config"
    
    # System permissions
    VIEW_SYSTEM = "view_system"
    START_SYSTEM = "start_system"
    STOP_SYSTEM = "stop_system"
    
    # Risk permissions
    VIEW_RISK = "view_risk"
    OVERRIDE_RISK = "override_risk"
    
    # Data permissions
    VIEW_DATA = "view_data"
    EXPORT_DATA = "export_data"
    
    # User permissions
    VIEW_USERS = "view_users"
    MANAGE_USERS = "manage_users"
    
    # Audit permissions
    VIEW_AUDIT = "view_audit"
    EXPORT_AUDIT = "export_audit"


class Role(Enum):
    """System roles"""
    ADMIN = "admin"
    TRADER = "trader"
    ANALYST = "analyst"
    VIEWER = "viewer"


# Role-Permission mapping
ROLE_PERMISSIONS = {
    Role.ADMIN: {
        # All permissions
        Permission.VIEW_TRADES, Permission.EXECUTE_TRADES, Permission.CANCEL_TRADES,
        Permission.VIEW_CONFIG, Permission.EDIT_CONFIG,
        Permission.VIEW_SYSTEM, Permission.START_SYSTEM, Permission.STOP_SYSTEM,
        Permission.VIEW_RISK, Permission.OVERRIDE_RISK,
        Permission.VIEW_DATA, Permission.EXPORT_DATA,
        Permission.VIEW_USERS, Permission.MANAGE_USERS,
        Permission.VIEW_AUDIT, Permission.EXPORT_AUDIT
    },
    Role.TRADER: {
        # Trading + viewing
        Permission.VIEW_TRADES, Permission.EXECUTE_TRADES, Permission.CANCEL_TRADES,
        Permission.VIEW_CONFIG,
        Permission.VIEW_SYSTEM,
        Permission.VIEW_RISK,
        Permission.VIEW_DATA,
        Permission.VIEW_AUDIT
    },
    Role.ANALYST: {
        # Analysis + viewing
        Permission.VIEW_TRADES,
        Permission.VIEW_CONFIG,
        Permission.VIEW_SYSTEM,
        Permission.VIEW_RISK,
        Permission.VIEW_DATA, Permission.EXPORT_DATA,
        Permission.VIEW_AUDIT, Permission.EXPORT_AUDIT
    },
    Role.VIEWER: {
        # Read-only
        Permission.VIEW_TRADES,
        Permission.VIEW_CONFIG,
        Permission.VIEW_SYSTEM,
        Permission.VIEW_RISK,
        Permission.VIEW_DATA,
        Permission.VIEW_AUDIT
    }
}


@dataclass
class User:
    """User with role and permissions"""
    user_id: str
    username: str
    role: Role
    email: Optional[str] = None
    active: bool = True
    
    def has_permission(self, permission: Permission) -> bool:
        """Check if user has a specific permission"""
        if not self.active:
            return False
        return permission in ROLE_PERMISSIONS.get(self.role, set())
    
    def has_any_permission(self, permissions: List[Permission]) -> bool:
        """Check if user has any of the specified permissions"""
        return any(self.has_permission(p) for p in permissions)
    
    def has_all_permissions(self, permissions: List[Permission]) -> bool:
        """Check if user has all of the specified permissions"""
        return all(self.has_permission(p) for p in permissions)
    
    def get_permissions(self) -> Set[Permission]:
        """Get all permissions for this user"""
        if not self.active:
            return set()
        return ROLE_PERMISSIONS.get(self.role, set())


class RBACManager:
    """Role-Based Access Control Manager"""
    
    def __init__(self):
        self.users = {}
        self._current_user = None
        logger.info("RBACManager initialized")
    
    def add_user(self, user: User):
        """Add a user"""
        self.users[user.user_id] = user
        logger.info(f"User added: {user.username} ({user.role.value})")
    
    def get_user(self, user_id: str) -> Optional[User]:
        """Get user by ID"""
        return self.users.get(user_id)
    
    def remove_user(self, user_id: str):
        """Remove a user"""
        if user_id in self.users:
            del self.users[user_id]
            logger.info(f"User removed: {user_id}")
    
    def set_current_user(self, user_id: str):
        """Set the current active user"""
        self._current_user = self.get_user(user_id)
        if self._current_user:
            logger.info(f"Current user set: {self._current_user.username}")
    
    def get_current_user(self) -> Optional[User]:
        """Get the current active user"""
        return self._current_user
    
    def check_permission(self, permission: Permission, user_id: Optional[str] = None) -> bool:
        """Check if user has permission"""
        user = self.get_user(user_id) if user_id else self._current_user
        if not user:
            return False
        return user.has_permission(permission)
    
    def require_permission(self, permission: Permission, user_id: Optional[str] = None):
        """Require permission or raise exception"""
        if not self.check_permission(permission, user_id):
            user = self.get_user(user_id) if user_id else self._current_user
            username = user.username if user else "Unknown"
            raise PermissionError(f"User {username} does not have permission: {permission.value}")
    
    def list_users(self) -> List[User]:
        """List all users"""
        return list(self.users.values())


# Global instance
_rbac_manager = None


def get_rbac_manager() -> RBACManager:
    """Get global RBAC manager instance"""
    global _rbac_manager
    if _rbac_manager is None:
        _rbac_manager = RBACManager()
    return _rbac_manager
