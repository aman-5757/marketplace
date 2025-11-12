# 🚗 Vehicle Marketplace API

A production-grade FastAPI application for vehicle accessories and services marketplace with comprehensive authentication, RBAC, and real-time chat functionality.

## 🌟 Features

### Core Features
- ✅ **Multiple Authentication Methods**
  - Mobile OTP (with Twilio integration)
  - Google OAuth 2.0
  - Apple Sign In
  
- ✅ **Role-Based Access Control (RBAC)**
  - Consumer
  - Vendor
  - Broker
  - Admin
  - Super Admin

- ✅ **Vehicle Marketplace**
  - Product listings (seat covers, accessories, etc.)
  - Service listings (maintenance, repair, etc.)
  - Advanced search with filters (vehicle model, price range, category)
  - Full-text search capability

- ✅ **Real-time Chat**
  - Consumer-Vendor messaging
  - Message history
  - Unread message tracking
  - File attachments support

### Technical Features
- ✅ **Production-Grade Logging**
  - Rotating file handlers
  - Separate error logs
  - Request/response logging
  - Performance metrics

- ✅ **Security**
  - JWT token-based authentication
  - Refresh token mechanism
  - CORS configuration
  - Input validation with Pydantic

- ✅ **Database**
  - MongoDB with async driver (Motor)
  - Optimized indexes
  - TTL indexes for OTP expiration

- ✅ **Docker Support**
  - Multi-stage Docker build
  - Docker Compose orchestration
  - Health checks
  - Non-root user security

## 📋 Prerequisites

- Python 3.11+
- Docker & Docker Compose (for containerized deployment)
- MongoDB 7.0+ (or use Docker Compose)

## 🚀 Quick Start

### 1. Clone the Repository

```bash
cd marketplace
```

### 2. Environment Setup

Create `.env` file from example:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
# Application
ENVIRONMENT=development
DEBUG=True
JWT_SECRET_KEY=your-super-secret-key-change-this

# MongoDB
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=vehicle_marketplace

# Development OTP (Mock)
MOCK_OTP_ENABLED=True
MOCK_OTP_CODE=123456

# Production Twilio (uncomment when ready)
# TWILIO_ACCOUNT_SID=your_twilio_sid
# TWILIO_AUTH_TOKEN=your_twilio_token
# TWILIO_PHONE_NUMBER=your_twilio_number

# OAuth (optional)
# GOOGLE_CLIENT_ID=your_google_client_id
# APPLE_CLIENT_ID=your_apple_client_id
```

### 3. Run with Docker Compose (Recommended)

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop services
docker-compose down
```

The API will be available at: http://localhost:8000

### 4. Run Locally (Alternative)

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start MongoDB (if not using Docker)
# Make sure MongoDB is running on localhost:27017

# Run the application
python -m uvicorn app.main:app --reload
```

## 📚 API Documentation

Once the application is running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc
- **Health Check**: http://localhost:8000/health

## 🔐 Authentication Flow

### 1. Pre-Login APIs (No Authentication Required)

#### Mobile OTP Login

```bash
# Step 1: Request OTP
POST /api/v1/auth/phone/send-otp
{
  "phone_number": "+1234567890"
}

# Step 2: Verify OTP
POST /api/v1/auth/phone/verify-otp
{
  "phone_number": "+1234567890",
  "otp_code": "123456",
  "user_type": "consumer",
  "full_name": "John Doe"
}

# Response: JWT tokens
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

#### Google OAuth

```bash
POST /api/v1/auth/google
{
  "id_token": "google_id_token_here",
  "user_type": "consumer"
}
```

#### Apple Sign In

```bash
POST /api/v1/auth/apple
{
  "id_token": "apple_id_token_here",
  "user_type": "vendor",
  "email": "user@example.com",
  "full_name": "Jane Doe"
}
```

#### Refresh Token

```bash
POST /api/v1/auth/refresh
{
  "refresh_token": "your_refresh_token"
}
```

### 2. Post-Login APIs (Authentication Required)

Add the access token to all subsequent requests:

```bash
Authorization: Bearer <access_token>
```

#### Get User Profile

```bash
GET /api/v1/users/me
```

#### Update Profile

```bash
PUT /api/v1/users/me
{
  "full_name": "Updated Name",
  "address": "123 Main St",
  "city": "New York"
}
```

## 🛍️ Marketplace APIs

### Search Products

```bash
# Public API - no authentication required
GET /api/v1/marketplace/products/search?query=seat+cover&vehicle_model=Civic&min_price=50&max_price=200
```

### Create Product (Vendor Only)

```bash
POST /api/v1/marketplace/products
Authorization: Bearer <access_token>
{
  "name": "Premium Leather Seat Cover",
  "description": "High-quality leather seat cover for Honda Civic",
  "category": "seat_covers",
  "price": 149.99,
  "vehicle_make": "Honda",
  "vehicle_model": "Civic",
  "vehicle_year": 2020,
  "stock_quantity": 10,
  "images": ["https://example.com/image1.jpg"]
}
```

### Search Services

```bash
GET /api/v1/marketplace/services/search?category=maintenance&vehicle_model=Accord
```

## 💬 Chat APIs

### Create Conversation

```bash
POST /api/v1/chat/conversations
Authorization: Bearer <access_token>
{
  "participant_id": "vendor_user_id",
  "initial_message": "Hi, I'm interested in your seat covers"
}
```

### Get Conversations

```bash
GET /api/v1/chat/conversations?page=1&limit=20
Authorization: Bearer <access_token>
```

### Get Messages

```bash
GET /api/v1/chat/conversations/{conversation_id}/messages?page=1&limit=50
Authorization: Bearer <access_token>
```

### Send Message

```bash
POST /api/v1/chat/messages
Authorization: Bearer <access_token>
{
  "conversation_id": "conv_id",
  "receiver_id": "receiver_user_id",
  "message_type": "text",
  "content": "When can I visit your shop?"
}
```

## 🏗️ Project Structure

```
marketplace/
├── app/
│   ├── config/          # Configuration and settings
│   ├── models/          # Data models and enums
│   ├── schemas/         # Pydantic schemas for validation
│   ├── routes/          # API endpoints
│   │   ├── auth.py      # Authentication routes (pre-login)
│   │   ├── users.py     # User management (post-login)
│   │   ├── products.py  # Marketplace routes
│   │   └── chat.py      # Chat functionality
│   ├── middleware/      # Authentication and RBAC middleware
│   ├── services/        # Business logic (JWT, OTP)
│   ├── utils/          # Database, logging utilities
│   └── main.py         # FastAPI application
├── logs/               # Application logs
├── tests/              # Test files
├── Dockerfile          # Docker configuration
├── docker-compose.yml  # Docker Compose orchestration
├── requirements.txt    # Python dependencies
└── README.md          # This file
```

## 🔒 Security Features

1. **JWT Authentication**: Secure token-based authentication with access and refresh tokens
2. **Password Hashing**: Using bcrypt for secure password storage (if needed)
3. **CORS**: Configurable CORS middleware
4. **Input Validation**: Pydantic models for request/response validation
5. **Rate Limiting**: Can be added using slowapi (not included by default)
6. **HTTPS**: Recommended for production (configure in reverse proxy)

## 📊 Database Schema

### Collections

- **users**: User profiles and authentication data
- **products**: Vehicle accessories listings
- **services**: Vehicle service offerings
- **conversations**: Chat conversations between users
- **chat_messages**: Individual chat messages
- **otp_verifications**: OTP codes for phone verification (with TTL)

### Indexes

- Full-text search on products and services
- User lookup indexes (email, phone, provider_id)
- Conversation and message indexes for performance
- TTL index on OTP verifications (auto-delete after expiration)

## 🧪 Testing

```bash
# Run tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_auth.py
```

## 📝 Logging

Logs are stored in the `logs/` directory:

- `app.log`: All application logs (INFO and above)
- `error.log`: Error logs only (ERROR and above)

Logs automatically rotate at 10MB with 5 backup files.

## 🌍 Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `ENVIRONMENT` | Environment (development/production) | development | No |
| `JWT_SECRET_KEY` | Secret key for JWT tokens | - | Yes |
| `MONGODB_URL` | MongoDB connection URL | mongodb://localhost:27017 | Yes |
| `MOCK_OTP_ENABLED` | Enable mock OTP for development | True | No |
| `TWILIO_ACCOUNT_SID` | Twilio account SID | - | Production |
| `TWILIO_AUTH_TOKEN` | Twilio auth token | - | Production |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID | - | Optional |
| `APPLE_CLIENT_ID` | Apple OAuth client ID | - | Optional |

## 🚀 Production Deployment

### 1. Update Environment Variables

```bash
ENVIRONMENT=production
DEBUG=False
MOCK_OTP_ENABLED=False
JWT_SECRET_KEY=<strong-random-secret>
TWILIO_ACCOUNT_SID=<your-twilio-sid>
TWILIO_AUTH_TOKEN=<your-twilio-token>
```

### 2. Use Production Database

```bash
MONGODB_URL=mongodb+srv://user:pass@cluster.mongodb.net/
```

### 3. Deploy with Docker

```bash
docker-compose -f docker-compose.yml up -d
```

### 4. Set Up Reverse Proxy (Nginx)

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 5. Enable HTTPS with Let's Encrypt

```bash
certbot --nginx -d your-domain.com
```

## 🛠️ Development

### Code Formatting

```bash
# Format code
black app/

# Check linting
flake8 app/

# Type checking
mypy app/
```

### Adding New Routes

1. Create route file in `app/routes/`
2. Import in `app/routes/__init__.py`
3. Include router in `app/main.py`

### Database Migrations

MongoDB is schema-less, but you can create migration scripts in a `migrations/` folder if needed.

## 📞 Support

For issues and questions:
- Create an issue in the repository
- Check the API documentation at `/api/v1/docs`

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- FastAPI for the excellent web framework
- MongoDB for the flexible database
- Twilio for SMS/OTP services
- Google and Apple for OAuth providers

---

**Happy Coding! 🚀**

