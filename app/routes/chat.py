"""
Chat routes for consumer-vendor communication
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from datetime import datetime
from typing import Optional, List

from app.schemas import (
    MessageCreate, MessageResponse,
    ConversationCreate, ConversationResponse, ConversationListResponse
)
from app.middleware import get_current_user
from app.utils import get_database, logger
from app.models import MessageType, UserType

router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/conversations", response_model=ConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    conversation: ConversationCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Create a new conversation with a vendor
    
    **Post-Login API** - Requires authentication
    
    Typically initiated by consumers to contact vendors
    """
    try:
        # Get participant details
        participant = await db.users.find_one({"_id": conversation.participant_id})
        
        if not participant:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Participant not found"
            )
        
        # Determine consumer and vendor
        if current_user["user_type"] == UserType.CONSUMER.value:
            consumer_id = current_user["_id"]
            vendor_id = conversation.participant_id
            
            if participant["user_type"] not in [UserType.VENDOR.value, UserType.BROKER.value]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Can only create conversation with vendors or brokers"
                )
        elif current_user["user_type"] in [UserType.VENDOR.value, UserType.BROKER.value]:
            consumer_id = conversation.participant_id
            vendor_id = current_user["_id"]
            
            if participant["user_type"] != UserType.CONSUMER.value:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Vendors can only create conversations with consumers"
                )
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admins cannot participate in chat conversations"
            )
        
        # Check if conversation already exists
        existing_conv = await db.conversations.find_one({
            "consumer_id": consumer_id,
            "vendor_id": vendor_id
        })
        
        if existing_conv:
            return ConversationResponse(
                id=existing_conv["_id"],
                consumer_id=existing_conv["consumer_id"],
                consumer_name=(await db.users.find_one({"_id": consumer_id}))["full_name"],
                vendor_id=existing_conv["vendor_id"],
                vendor_name=(await db.users.find_one({"_id": vendor_id}))["full_name"],
                last_message=existing_conv.get("last_message"),
                last_message_at=existing_conv.get("last_message_at"),
                unread_count=existing_conv.get("unread_count", 0),
                created_at=existing_conv["created_at"],
                updated_at=existing_conv["updated_at"]
            )
        
        # Create new conversation
        conversation_data = {
            "_id": f"conv_{datetime.utcnow().timestamp()}_{consumer_id}_{vendor_id}",
            "consumer_id": consumer_id,
            "vendor_id": vendor_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        await db.conversations.insert_one(conversation_data)
        
        # Send initial message if provided
        if conversation.initial_message:
            message_data = {
                "_id": f"msg_{datetime.utcnow().timestamp()}",
                "conversation_id": conversation_data["_id"],
                "sender_id": current_user["_id"],
                "receiver_id": conversation.participant_id,
                "message_type": MessageType.TEXT.value,
                "content": conversation.initial_message,
                "is_read": False,
                "created_at": datetime.utcnow()
            }
            
            await db.chat_messages.insert_one(message_data)
            
            # Update conversation
            await db.conversations.update_one(
                {"_id": conversation_data["_id"]},
                {
                    "$set": {
                        "last_message": conversation.initial_message,
                        "last_message_at": datetime.utcnow(),
                        "updated_at": datetime.utcnow()
                    }
                }
            )
        
        logger.info(f"Conversation created: {conversation_data['_id']}")
        
        return ConversationResponse(
            id=conversation_data["_id"],
            consumer_id=consumer_id,
            consumer_name=current_user.get("full_name") if current_user["_id"] == consumer_id else participant.get("full_name"),
            vendor_id=vendor_id,
            vendor_name=participant.get("full_name") if current_user["_id"] != vendor_id else current_user.get("full_name"),
            last_message=conversation.initial_message,
            last_message_at=datetime.utcnow() if conversation.initial_message else None,
            unread_count=0,
            created_at=conversation_data["created_at"],
            updated_at=conversation_data["updated_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error creating conversation: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create conversation"
        )


@router.get("/conversations", response_model=ConversationListResponse)
async def get_conversations(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Get all conversations for current user
    
    **Post-Login API** - Requires authentication
    """
    try:
        # Build query based on user type
        if current_user["user_type"] == UserType.CONSUMER.value:
            query = {"consumer_id": current_user["_id"]}
        elif current_user["user_type"] in [UserType.VENDOR.value, UserType.BROKER.value]:
            query = {"vendor_id": current_user["_id"]}
        else:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admins cannot access chat conversations"
            )
        
        # Get total count
        total = await db.conversations.count_documents(query)
        
        # Get conversations
        skip = (page - 1) * limit
        cursor = db.conversations.find(query).sort("updated_at", -1).skip(skip).limit(limit)
        conversations = await cursor.to_list(length=limit)
        
        # Get user names
        user_ids = set()
        for conv in conversations:
            user_ids.add(conv["consumer_id"])
            user_ids.add(conv["vendor_id"])
        
        users = await db.users.find(
            {"_id": {"$in": list(user_ids)}},
            {"_id": 1, "full_name": 1}
        ).to_list(length=len(user_ids))
        
        user_map = {u["_id"]: u.get("full_name") for u in users}
        
        result = [
            ConversationResponse(
                id=conv["_id"],
                consumer_id=conv["consumer_id"],
                consumer_name=user_map.get(conv["consumer_id"]),
                vendor_id=conv["vendor_id"],
                vendor_name=user_map.get(conv["vendor_id"]),
                last_message=conv.get("last_message"),
                last_message_at=conv.get("last_message_at"),
                unread_count=conv.get("unread_count", 0),
                created_at=conv["created_at"],
                updated_at=conv["updated_at"]
            )
            for conv in conversations
        ]
        
        return ConversationListResponse(
            conversations=result,
            total=total,
            page=page,
            limit=limit
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting conversations: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get conversations"
        )


@router.get("/conversations/{conversation_id}/messages", response_model=List[MessageResponse])
async def get_messages(
    conversation_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Get messages in a conversation
    
    **Post-Login API** - Requires authentication
    """
    try:
        # Verify access to conversation
        conversation = await db.conversations.find_one({"_id": conversation_id})
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        
        if current_user["_id"] not in [conversation["consumer_id"], conversation["vendor_id"]]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to access this conversation"
            )
        
        # Get messages
        skip = (page - 1) * limit
        cursor = db.chat_messages.find(
            {"conversation_id": conversation_id}
        ).sort("created_at", -1).skip(skip).limit(limit)
        
        messages = await cursor.to_list(length=limit)
        
        # Mark messages as read
        await db.chat_messages.update_many(
            {
                "conversation_id": conversation_id,
                "receiver_id": current_user["_id"],
                "is_read": False
            },
            {"$set": {"is_read": True}}
        )
        
        # Reverse to show oldest first
        messages.reverse()
        
        return [
            MessageResponse(
                id=msg["_id"],
                conversation_id=msg["conversation_id"],
                sender_id=msg["sender_id"],
                receiver_id=msg["receiver_id"],
                message_type=msg["message_type"],
                content=msg["content"],
                attachment_url=msg.get("attachment_url"),
                is_read=msg.get("is_read", False),
                created_at=msg["created_at"]
            )
            for msg in messages
        ]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting messages: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get messages"
        )


@router.post("/messages", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def send_message(
    message: MessageCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """
    Send a message in a conversation
    
    **Post-Login API** - Requires authentication
    """
    try:
        # Verify conversation exists and user has access
        conversation = await db.conversations.find_one({"_id": message.conversation_id})
        
        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
        
        if current_user["_id"] not in [conversation["consumer_id"], conversation["vendor_id"]]:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to send messages in this conversation"
            )
        
        # Verify receiver is part of conversation
        if message.receiver_id not in [conversation["consumer_id"], conversation["vendor_id"]]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Receiver is not part of this conversation"
            )
        
        # Create message
        message_data = {
            "_id": f"msg_{datetime.utcnow().timestamp()}_{current_user['_id']}",
            "conversation_id": message.conversation_id,
            "sender_id": current_user["_id"],
            "receiver_id": message.receiver_id,
            "message_type": message.message_type.value,
            "content": message.content,
            "attachment_url": message.attachment_url,
            "is_read": False,
            "created_at": datetime.utcnow()
        }
        
        await db.chat_messages.insert_one(message_data)
        
        # Update conversation
        await db.conversations.update_one(
            {"_id": message.conversation_id},
            {
                "$set": {
                    "last_message": message.content,
                    "last_message_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                "$inc": {"unread_count": 1}
            }
        )
        
        logger.info(f"Message sent: {message_data['_id']}")
        
        return MessageResponse(
            id=message_data["_id"],
            conversation_id=message_data["conversation_id"],
            sender_id=message_data["sender_id"],
            receiver_id=message_data["receiver_id"],
            message_type=message_data["message_type"],
            content=message_data["content"],
            attachment_url=message_data.get("attachment_url"),
            is_read=message_data["is_read"],
            created_at=message_data["created_at"]
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending message: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to send message"
        )

