"""
MongoDB database connection and utilities
"""
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional
from app.config import get_settings
from app.utils.logger import get_logger

settings = get_settings()
logger = get_logger()


class Database:
    """MongoDB database manager"""
    
    client: Optional[AsyncIOMotorClient] = None
    db: Optional[AsyncIOMotorDatabase] = None
    
    @classmethod
    async def connect_db(cls):
        """Connect to MongoDB"""
        try:
            logger.info(f"Connecting to MongoDB at {settings.MONGODB_URL}")
            cls.client = AsyncIOMotorClient(
                settings.MONGODB_URL,
                serverSelectionTimeoutMS=5000,
                connectTimeoutMS=5000
            )
            cls.db = cls.client[settings.MONGODB_DB_NAME]
            
            # Test connection
            await cls.client.admin.command('ping')
            logger.info(f"Successfully connected to MongoDB database: {settings.MONGODB_DB_NAME}")
            
            # Create indexes
            await cls.create_indexes()
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {str(e)}")
            raise
    
    @classmethod
    async def close_db(cls):
        """Close MongoDB connection"""
        if cls.client:
            logger.info("Closing MongoDB connection")
            cls.client.close()
            logger.info("MongoDB connection closed")
    
    @classmethod
    async def create_indexes(cls):
        """Create database indexes for performance"""
        try:
            # Users collection indexes
            await cls.db.users.create_index("email", unique=True, sparse=True)
            await cls.db.users.create_index("phone_number", unique=True, sparse=True)
            await cls.db.users.create_index("user_type")
            await cls.db.users.create_index("is_active")
            
            # Products collection indexes
            await cls.db.products.create_index("vendor_id")
            await cls.db.products.create_index("category")
            await cls.db.products.create_index("vehicle_model")
            await cls.db.products.create_index("is_active")
            await cls.db.products.create_index([("name", "text"), ("description", "text")])
            
            # Services collection indexes
            await cls.db.services.create_index("vendor_id")
            await cls.db.services.create_index("category")
            await cls.db.services.create_index("vehicle_model")
            await cls.db.services.create_index("is_active")
            await cls.db.services.create_index([("name", "text"), ("description", "text")])
            
            # Chat messages collection indexes
            await cls.db.chat_messages.create_index([("conversation_id", 1), ("created_at", -1)])
            await cls.db.chat_messages.create_index("sender_id")
            await cls.db.chat_messages.create_index("receiver_id")
            
            # Conversations collection indexes
            await cls.db.conversations.create_index("consumer_id")
            await cls.db.conversations.create_index("vendor_id")
            await cls.db.conversations.create_index("updated_at")
            
            # OTP verification collection indexes (TTL index)
            await cls.db.otp_verifications.create_index("expires_at", expireAfterSeconds=0)
            await cls.db.otp_verifications.create_index("phone_number")
            
            logger.info("Database indexes created successfully")
            
        except Exception as e:
            logger.warning(f"Error creating indexes: {str(e)}")
    
    @classmethod
    def get_db(cls) -> AsyncIOMotorDatabase:
        """Get database instance"""
        if cls.db is None:
            raise Exception("Database not initialized. Call connect_db() first.")
        return cls.db


# Dependency for FastAPI routes
async def get_database() -> AsyncIOMotorDatabase:
    """FastAPI dependency to get database"""
    return Database.get_db()

