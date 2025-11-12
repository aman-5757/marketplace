"""
User routes (post-login APIs)
"""
from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime

from app.schemas import UserResponse, UserUpdate
from app.middleware import get_current_user, require_admin
from app.utils import get_database, logger

router = APIRouter(prefix="/users", tags=["Users (Post-Login)"])


@router.get("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def get_current_user_profile(
    current_user: dict = Depends(get_current_user)
):
    """
    Get current user profile data
    
    **Post-Login API** - Requires authentication
    
    Returns complete user profile information for the authenticated user
    """
    return UserResponse(
        id=current_user["_id"],
        email=current_user.get("email"),
        phone_number=current_user.get("phone_number"),
        full_name=current_user.get("full_name"),
        user_type=current_user["user_type"],
        profile_picture=current_user.get("profile_picture"),
        is_active=current_user["is_active"],
        is_verified=current_user.get("is_verified", False),
        created_at=current_user["created_at"]
    )


@router.put("/me", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def update_current_user_profile(
    user_update: UserUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Update current user profile
    
    **Post-Login API** - Requires authentication
    
    Allows users to update their profile information
    """
    try:
        # Prepare update data (only non-None fields)
        update_data = {
            k: v for k, v in user_update.dict(exclude_unset=True).items()
            if v is not None
        }
        
        if not update_data:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No data provided for update"
            )
        
        update_data["updated_at"] = datetime.utcnow()
        
        # Update user
        result = await db.users.update_one(
            {"_id": current_user["_id"]},
            {"$set": update_data}
        )
        
        if result.modified_count == 0:
            logger.warning(f"No changes made to user: {current_user['_id']}")
        
        # Get updated user
        updated_user = await db.users.find_one({"_id": current_user["_id"]})
        
        logger.info(f"User profile updated: {current_user['_id']}")
        
        return UserResponse(
            id=updated_user["_id"],
            email=updated_user.get("email"),
            phone_number=updated_user.get("phone_number"),
            full_name=updated_user.get("full_name"),
            user_type=updated_user["user_type"],
            profile_picture=updated_user.get("profile_picture"),
            is_active=updated_user["is_active"],
            is_verified=updated_user.get("is_verified", False),
            created_at=updated_user["created_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating user profile: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update profile"
        )


@router.get("/{user_id}", response_model=UserResponse, status_code=status.HTTP_200_OK)
async def get_user_by_id(
    user_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Get user by ID
    
    **Post-Login API** - Requires authentication
    
    Returns public profile information for any user
    """
    try:
        user = await db.users.find_one({"_id": user_id, "is_active": True})
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse(
            id=user["_id"],
            email=user.get("email"),
            phone_number=user.get("phone_number"),
            full_name=user.get("full_name"),
            user_type=user["user_type"],
            profile_picture=user.get("profile_picture"),
            is_active=user["is_active"],
            is_verified=user.get("is_verified", False),
            created_at=user["created_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get user"
        )


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def deactivate_current_user(
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Deactivate current user account
    
    **Post-Login API** - Requires authentication
    
    Soft deletes the user account by setting is_active to False
    """
    try:
        await db.users.update_one(
            {"_id": current_user["_id"]},
            {
                "$set": {
                    "is_active": False,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        
        logger.info(f"User account deactivated: {current_user['_id']}")
        
    except Exception as e:
        logger.error(f"Error deactivating user: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to deactivate account"
        )


@router.get("/", response_model=list[UserResponse], status_code=status.HTTP_200_OK)
async def list_users(
    skip: int = 0,
    limit: int = 20,
    user_type: str = None,
    current_user: dict = Depends(require_admin),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    List all users (Admin only)
    
    **Post-Login API** - Requires Admin role
    
    Returns paginated list of users
    """
    try:
        query = {"is_active": True}
        if user_type:
            query["user_type"] = user_type
        
        cursor = db.users.find(query).skip(skip).limit(limit)
        users = await cursor.to_list(length=limit)
        
        return [
            UserResponse(
                id=user["_id"],
                email=user.get("email"),
                phone_number=user.get("phone_number"),
                full_name=user.get("full_name"),
                user_type=user["user_type"],
                profile_picture=user.get("profile_picture"),
                is_active=user["is_active"],
                is_verified=user.get("is_verified", False),
                created_at=user["created_at"]
            )
            for user in users
        ]
        
    except Exception as e:
        logger.error(f"Error listing users: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list users"
        )

