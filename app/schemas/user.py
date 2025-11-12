"""
User schemas for request/response models
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from app.models import UserType, AuthProvider


class UserBase(BaseModel):
    """Base user schema"""
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None
    full_name: Optional[str] = None
    user_type: UserType = UserType.CONSUMER
    
    @validator('phone_number')
    def validate_phone(cls, v):
        if v and not v.startswith('+'):
            raise ValueError('Phone number must start with country code (e.g., +1)')
        return v


class UserCreate(UserBase):
    """Schema for creating a user"""
    auth_provider: AuthProvider
    provider_id: Optional[str] = None


class UserUpdate(BaseModel):
    """Schema for updating user profile"""
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    profile_picture: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None


class UserInDB(UserBase):
    """User schema as stored in database"""
    id: str = Field(alias="_id")
    auth_provider: AuthProvider
    provider_id: Optional[str] = None
    profile_picture: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None
    is_active: bool = True
    is_verified: bool = False
    created_at: datetime
    updated_at: datetime
    
    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class UserResponse(BaseModel):
    """User response schema (public data)"""
    id: str
    email: Optional[str] = None
    phone_number: Optional[str] = None
    full_name: Optional[str] = None
    user_type: UserType
    profile_picture: Optional[str] = None
    is_active: bool
    is_verified: bool
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class VendorProfile(BaseModel):
    """Extended profile for vendors"""
    business_name: str
    business_description: Optional[str] = None
    business_address: str
    business_phone: str
    business_email: EmailStr
    gst_number: Optional[str] = None
    years_in_business: Optional[int] = None
    rating: float = 0.0
    total_ratings: int = 0
    is_verified_vendor: bool = False


class BrokerProfile(BaseModel):
    """Extended profile for brokers"""
    company_name: str
    license_number: str
    service_areas: list[str] = []
    commission_rate: Optional[float] = None
    rating: float = 0.0
    total_ratings: int = 0

