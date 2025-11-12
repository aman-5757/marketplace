"""
Role-Based Access Control (RBAC) middleware
"""
from fastapi import HTTPException, status, Depends
from typing import List
from app.models import UserType
from app.middleware.auth import get_current_user
from app.utils.logger import logger


class RoleChecker:
    """Role-based permission checker"""
    
    def __init__(self, allowed_roles: List[UserType]):
        """
        Initialize role checker
        
        Args:
            allowed_roles: List of allowed user types
        """
        self.allowed_roles = allowed_roles
    
    def __call__(self, current_user: dict = Depends(get_current_user)):
        """
        Check if user has required role
        
        Args:
            current_user: Current authenticated user
            
        Returns:
            User if authorized
            
        Raises:
            HTTPException: If user doesn't have required role
        """
        user_type = current_user.get("user_type")
        
        if user_type not in self.allowed_roles:
            logger.warning(
                f"User {current_user.get('_id')} with role {user_type} "
                f"attempted to access endpoint requiring roles {self.allowed_roles}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access forbidden. Required roles: {[role.value for role in self.allowed_roles]}"
            )
        
        return current_user


# Common role combinations
require_consumer = RoleChecker([UserType.CONSUMER, UserType.ADMIN, UserType.SUPER_ADMIN])
require_vendor = RoleChecker([UserType.VENDOR, UserType.ADMIN, UserType.SUPER_ADMIN])
require_broker = RoleChecker([UserType.BROKER, UserType.ADMIN, UserType.SUPER_ADMIN])
require_admin = RoleChecker([UserType.ADMIN, UserType.SUPER_ADMIN])
require_super_admin = RoleChecker([UserType.SUPER_ADMIN])


def require_vendor_or_broker(current_user: dict = Depends(get_current_user)):
    """Allow vendors and brokers"""
    user_type = current_user.get("user_type")
    allowed = [UserType.VENDOR, UserType.BROKER, UserType.ADMIN, UserType.SUPER_ADMIN]
    
    if user_type not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access forbidden. Vendor or Broker role required."
        )
    
    return current_user


def require_any_authenticated(current_user: dict = Depends(get_current_user)):
    """Allow any authenticated user"""
    return current_user

