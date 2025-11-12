"""
Pytest configuration and fixtures
"""
import pytest
from fastapi.testclient import TestClient
from motor.motor_asyncio import AsyncIOMotorClient
from app.main import app
from app.config import get_settings

settings = get_settings()


@pytest.fixture
def client():
    """Test client fixture"""
    return TestClient(app)


@pytest.fixture
async def test_db():
    """Test database fixture"""
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[f"{settings.MONGODB_DB_NAME}_test"]
    yield db
    # Cleanup
    await client.drop_database(f"{settings.MONGODB_DB_NAME}_test")
    client.close()


@pytest.fixture
def mock_user():
    """Mock user fixture"""
    return {
        "_id": "test_user_123",
        "email": "test@example.com",
        "phone_number": "+1234567890",
        "full_name": "Test User",
        "user_type": "consumer",
        "is_active": True,
        "is_verified": True
    }

