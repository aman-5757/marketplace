"""
Authentication routes (pre-login APIs)
"""
from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from google.oauth2 import id_token
from google.auth.transport import requests as google_requests
import jwt
from typing import Optional

from app.schemas import (
    PhoneLoginRequest, OTPVerifyRequest, GoogleAuthRequest, AppleAuthRequest,
    TokenResponse, RefreshTokenRequest, OTPResponse
)
from app.services import JWTService, OTPService
from app.middleware import verify_refresh_token
from app.utils import get_database, logger
from app.config import get_settings
from app.models import AuthProvider

router = APIRouter(prefix="/auth", tags=["Authentication (Pre-Login)"])
settings = get_settings()


@router.post("/phone/send-otp", response_model=OTPResponse, status_code=status.HTTP_200_OK)
async def send_otp(
    request: PhoneLoginRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Send OTP to phone number for authentication
    
    **Pre-Login API** - No authentication required
    """
    try:
        otp_service = OTPService(db)
        result = await otp_service.send_otp(request.phone_number)
        
        if not result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=result["message"]
            )
        
        return OTPResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in send_otp: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send OTP"
        )


@router.post("/phone/verify-otp", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def verify_otp(
    request: OTPVerifyRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Verify OTP and authenticate user
    
    **Pre-Login API** - No authentication required
    
    Creates new user if doesn't exist
    """
    try:
        # Verify OTP
        otp_service = OTPService(db)
        verification_result = await otp_service.verify_otp(
            request.phone_number,
            request.otp_code
        )
        
        if not verification_result["success"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=verification_result["message"]
            )
        
        # Find or create user
        user = await db.users.find_one({"phone_number": request.phone_number})
        
        if user is None:
            # Create new user
            user_data = {
                "_id": f"user_{datetime.utcnow().timestamp()}_{request.phone_number}",
                "phone_number": request.phone_number,
                "full_name": request.full_name,
                "user_type": request.user_type.value,
                "auth_provider": AuthProvider.PHONE.value,
                "is_active": True,
                "is_verified": True,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            await db.users.insert_one(user_data)
            user = user_data
            logger.info(f"New user created via phone: {user['_id']}")
        else:
            # Update last login
            await db.users.update_one(
                {"_id": user["_id"]},
                {
                    "$set": {
                        "updated_at": datetime.utcnow(),
                        "is_verified": True
                    }
                }
            )
            logger.info(f"User logged in via phone: {user['_id']}")
        
        # Generate tokens
        tokens = JWTService.create_tokens(user["_id"], user["user_type"])
        
        return TokenResponse(**tokens)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in verify_otp: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Authentication failed"
        )


@router.post("/google", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def google_auth(
    request: GoogleAuthRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Authenticate with Google OAuth
    
    **Pre-Login API** - No authentication required
    
    Creates new user if doesn't exist
    """
    try:
        # Verify Google ID token
        if not settings.GOOGLE_CLIENT_ID:
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail="Google authentication not configured"
            )
        
        try:
            idinfo = id_token.verify_oauth2_token(
                request.id_token,
                google_requests.Request(),
                settings.GOOGLE_CLIENT_ID
            )
            
            if idinfo['iss'] not in ['accounts.google.com', 'https://accounts.google.com']:
                raise ValueError('Wrong issuer.')
            
            google_id = idinfo['sub']
            email = idinfo.get('email')
            full_name = idinfo.get('name')
            profile_picture = idinfo.get('picture')
            
        except ValueError as e:
            logger.warning(f"Invalid Google token: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Google token"
            )
        
        # Find or create user
        user = await db.users.find_one({
            "auth_provider": AuthProvider.GOOGLE.value,
            "provider_id": google_id
        })
        
        if user is None:
            # Create new user
            user_data = {
                "_id": f"user_{datetime.utcnow().timestamp()}_{google_id}",
                "email": email,
                "full_name": full_name,
                "profile_picture": profile_picture,
                "user_type": request.user_type.value,
                "auth_provider": AuthProvider.GOOGLE.value,
                "provider_id": google_id,
                "is_active": True,
                "is_verified": True,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            await db.users.insert_one(user_data)
            user = user_data
            logger.info(f"New user created via Google: {user['_id']}")
        else:
            # Update last login
            await db.users.update_one(
                {"_id": user["_id"]},
                {"$set": {"updated_at": datetime.utcnow()}}
            )
            logger.info(f"User logged in via Google: {user['_id']}")
        
        # Generate tokens
        tokens = JWTService.create_tokens(user["_id"], user["user_type"])
        
        return TokenResponse(**tokens)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in google_auth: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google authentication failed"
        )


@router.post("/apple", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def apple_auth(
    request: AppleAuthRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Authenticate with Apple Sign In
    
    **Pre-Login API** - No authentication required
    
    Creates new user if doesn't exist
    """
    try:
        if not settings.APPLE_CLIENT_ID:
            raise HTTPException(
                status_code=status.HTTP_501_NOT_IMPLEMENTED,
                detail="Apple authentication not configured"
            )
        
        # Decode Apple ID token (without verification for development)
        # In production, you should verify the token with Apple's public key
        try:
            decoded_token = jwt.decode(
                request.id_token,
                options={"verify_signature": False}  # TODO: Implement proper verification in production
            )
            
            apple_id = decoded_token.get('sub')
            email = decoded_token.get('email') or request.email
            
        except Exception as e:
            logger.warning(f"Invalid Apple token: {str(e)}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid Apple token"
            )
        
        if not apple_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid Apple token payload"
            )
        
        # Find or create user
        user = await db.users.find_one({
            "auth_provider": AuthProvider.APPLE.value,
            "provider_id": apple_id
        })
        
        if user is None:
            # Create new user
            user_data = {
                "_id": f"user_{datetime.utcnow().timestamp()}_{apple_id}",
                "email": email,
                "full_name": request.full_name,
                "user_type": request.user_type.value,
                "auth_provider": AuthProvider.APPLE.value,
                "provider_id": apple_id,
                "is_active": True,
                "is_verified": True,
                "created_at": datetime.utcnow(),
                "updated_at": datetime.utcnow()
            }
            
            await db.users.insert_one(user_data)
            user = user_data
            logger.info(f"New user created via Apple: {user['_id']}")
        else:
            # Update last login
            await db.users.update_one(
                {"_id": user["_id"]},
                {"$set": {"updated_at": datetime.utcnow()}}
            )
            logger.info(f"User logged in via Apple: {user['_id']}")
        
        # Generate tokens
        tokens = JWTService.create_tokens(user["_id"], user["user_type"])
        
        return TokenResponse(**tokens)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in apple_auth: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Apple authentication failed"
        )


@router.post("/refresh", response_model=TokenResponse, status_code=status.HTTP_200_OK)
async def refresh_access_token(
    request: RefreshTokenRequest,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Refresh access token using refresh token
    
    **Pre-Login API** - No authentication required (uses refresh token)
    """
    try:
        # Manually decode the refresh token
        payload = JWTService.decode_token(request.refresh_token)
        
        if payload is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired refresh token"
            )
        
        if not JWTService.verify_token_type(payload, "refresh"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token type"
            )
        
        user_id = payload.get("sub")
        
        # Verify user still exists and is active
        user = await db.users.find_one({"_id": user_id, "is_active": True})
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or inactive"
            )
        
        # Generate new tokens
        tokens = JWTService.create_tokens(user["_id"], user["user_type"])
        
        return TokenResponse(**tokens)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in refresh_access_token: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Token refresh failed"
        )

