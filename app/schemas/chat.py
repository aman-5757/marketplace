"""
Chat schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from app.models import MessageType


class MessageCreate(BaseModel):
    """Schema for creating a chat message"""
    conversation_id: str
    receiver_id: str
    message_type: MessageType = MessageType.TEXT
    content: str = Field(..., min_length=1)
    attachment_url: Optional[str] = None


class MessageResponse(BaseModel):
    """Chat message response schema"""
    id: str
    conversation_id: str
    sender_id: str
    receiver_id: str
    message_type: MessageType
    content: str
    attachment_url: Optional[str] = None
    is_read: bool
    created_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ConversationCreate(BaseModel):
    """Schema for creating a conversation"""
    participant_id: str
    initial_message: Optional[str] = None


class ConversationResponse(BaseModel):
    """Conversation response schema"""
    id: str
    consumer_id: str
    consumer_name: Optional[str] = None
    vendor_id: str
    vendor_name: Optional[str] = None
    last_message: Optional[str] = None
    last_message_at: Optional[datetime] = None
    unread_count: int = 0
    created_at: datetime
    updated_at: datetime
    
    class Config:
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class ConversationListResponse(BaseModel):
    """List of conversations"""
    conversations: List[ConversationResponse]
    total: int
    page: int
    limit: int

