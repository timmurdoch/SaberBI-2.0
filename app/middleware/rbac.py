"""
Role-Based Access Control (RBAC) middleware and decorators.
"""
from typing import List, Callable
from functools import wraps
from fastapi import HTTPException, status, Depends
from app.models.user import User
from app.utils.auth import get_current_user


# Role hierarchy (higher value = more permissions)
ROLE_HIERARCHY = {
    "viewer": 1,
    "analyst": 2,
    "org_admin": 3,
    "super_admin": 4
}


# Permission definitions
PERMISSIONS = {
    # Facility permissions
    "facilities.create": ["analyst", "org_admin", "super_admin"],
    "facilities.read": ["viewer", "analyst", "org_admin", "super_admin"],
    "facilities.update": ["analyst", "org_admin", "super_admin"],
    "facilities.delete": ["org_admin", "super_admin"],

    # Data permissions
    "data.upload": ["analyst", "org_admin", "super_admin"],
    "data.query": ["analyst", "org_admin", "super_admin"],
    "data.delete": ["org_admin", "super_admin"],

    # Dashboard permissions
    "dashboards.create": ["analyst", "org_admin", "super_admin"],
    "dashboards.read": ["viewer", "analyst", "org_admin", "super_admin"],
    "dashboards.update": ["analyst", "org_admin", "super_admin"],
    "dashboards.delete": ["org_admin", "super_admin"],
    "dashboards.share": ["analyst", "org_admin", "super_admin"],

    # User management permissions
    "users.manage": ["super_admin"],
    "users.read": ["org_admin", "super_admin"],

    # Catchment analysis permissions
    "catchment.generate": ["analyst", "org_admin", "super_admin"],
}


def has_permission(user: User, permission: str) -> bool:
    """
    Check if user has a specific permission.

    Args:
        user: User object
        permission: Permission string (e.g., "facilities.create")

    Returns:
        True if user has permission, False otherwise
    """
    allowed_roles = PERMISSIONS.get(permission, [])
    return user.role in allowed_roles


def has_role(user: User, required_roles: List[str]) -> bool:
    """
    Check if user has one of the required roles.

    Args:
        user: User object
        required_roles: List of allowed roles

    Returns:
        True if user has one of the required roles
    """
    return user.role in required_roles


def has_minimum_role(user: User, minimum_role: str) -> bool:
    """
    Check if user has minimum role level (uses hierarchy).

    Args:
        user: User object
        minimum_role: Minimum required role

    Returns:
        True if user's role is equal to or higher than minimum
    """
    user_level = ROLE_HIERARCHY.get(user.role, 0)
    required_level = ROLE_HIERARCHY.get(minimum_role, 0)
    return user_level >= required_level


def check_client_access(user: User, resource_client_id: str) -> bool:
    """
    Check if user can access resource from another client.

    Super admins can access all clients.
    Other users can only access their own client's resources.

    Args:
        user: User object
        resource_client_id: Client ID of the resource

    Returns:
        True if user can access resource
    """
    if user.role == "super_admin":
        return True

    return user.client_id == resource_client_id


class PermissionChecker:
    """Dependency class for checking permissions."""

    def __init__(self, required_permission: str):
        self.required_permission = required_permission

    def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        """Check if current user has required permission."""
        if not has_permission(current_user, self.required_permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required: {self.required_permission}"
            )
        return current_user


class RoleChecker:
    """Dependency class for checking roles."""

    def __init__(self, allowed_roles: List[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        """Check if current user has one of the allowed roles."""
        if not has_role(current_user, self.allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient role. Required one of: {', '.join(self.allowed_roles)}"
            )
        return current_user


class MinimumRoleChecker:
    """Dependency class for checking minimum role level."""

    def __init__(self, minimum_role: str):
        self.minimum_role = minimum_role

    def __call__(self, current_user: User = Depends(get_current_user)) -> User:
        """Check if current user has minimum role level."""
        if not has_minimum_role(current_user, self.minimum_role):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient role. Minimum required: {self.minimum_role}"
            )
        return current_user


def require_permission(permission: str):
    """
    Decorator to require specific permission for a route.

    Usage:
        @router.get("/facilities/")
        @require_permission("facilities.read")
        async def get_facilities(user: User = Depends(get_current_user)):
            ...
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Get user from kwargs (injected by Depends)
            user = kwargs.get("current_user") or kwargs.get("user")

            if not user:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Authentication required"
                )

            if not has_permission(user, permission):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Insufficient permissions. Required: {permission}"
                )

            return await func(*args, **kwargs)

        return wrapper
    return decorator
