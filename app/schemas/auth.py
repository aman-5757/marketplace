"""
Authentication schemas
"""
from pydantic import BaseModel, EmailStr, validator
from typing import Optional
from app.models import UserType


class PhoneLoginRequest(BaseModel):
    """Request schema for phone login (send OTP)"""
    phone_number: str
    
    @validator('phone_number')
    def validate_phone(cls, v):
        if not v.startswith('+'):
            raise ValueError('Phone number must start with country code (e.g., +1)')
        if len(v) < 10:
            raise ValueError('Invalid phone number')
        return v


class OTPVerifyRequest(BaseModel):
    """Request schema for OTP verification"""
    phone_number: str
    otp_code: str
    user_type: UserType = UserType.CONSUMER
    full_name: Optional[str] = None


class GoogleAuthRequest(BaseModel):
    """Request schema for Google authentication"""
    id_token: str
    user_type: UserType = UserType.CONSUMER


class AppleAuthRequest(BaseModel):
    """Request schema for Apple authentication"""
    id_token: str
    user_type: UserType = UserType.CONSUMER
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None


class TokenResponse(BaseModel):
    """Response schema for authentication tokens"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshTokenRequest(BaseModel):
    """Request schema for refreshing access token"""
    refresh_token: str


class OTPResponse(BaseModel):
    """Response schema for OTP send"""
    success: bool
    message: str
    phone_number: str
    expires_in: int = 300  # 5 minutes

