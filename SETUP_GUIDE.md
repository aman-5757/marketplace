# 🚀 Setup Guide - Vehicle Marketplace API

This guide will help you set up the Vehicle Marketplace API locally for development.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.11+**: [Download Python](https://www.python.org/downloads/)
- **Docker & Docker Compose**: [Install Docker](https://docs.docker.com/get-docker/)
- **Git**: [Install Git](https://git-scm.com/downloads)

## Step-by-Step Setup

### Option 1: Quick Start with Docker (Recommended)

This is the easiest way to get started. Docker will handle all dependencies.

```bash
# 1. Navigate to project directory
cd marketplace

# 2. Create environment file
cp .env.development .env

# 3. Start all services with Docker Compose
docker-compose up -d

# 4. Check if services are running
docker-compose ps

# 5. View API logs
docker-compose logs -f api
```

**That's it!** The API is now running at:
- API: http://localhost:8000
- API Docs: http://localhost:8000/api/v1/docs
- Health: http://localhost:8000/health

To view the database with Mongo Express:
```bash
# Start with dev profile for Mongo Express UI
docker-compose --profile dev up -d

# Access Mongo Express at http://localhost:8081
# Username: admin
# Password: admin123
```

### Option 2: Local Development Setup

If you prefer to run the API locally without Docker:

#### Step 1: Install MongoDB

**macOS (using Homebrew):**
```bash
brew tap mongodb/brew
brew install mongodb-community@7.0
brew services start mongodb-community@7.0
```

**Ubuntu/Debian:**
```bash
sudo apt-get install gnupg curl
curl -fsSL https://www.mongodb.org/static/pgp/server-7.0.asc | \
   sudo gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor
echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list
sudo apt-get update
sudo apt-get install -y mongodb-org
sudo systemctl start mongod
```

**Windows:**
Download and install from [MongoDB Download Center](https://www.mongodb.com/try/download/community)

#### Step 2: Set Up Python Environment

```bash
# 1. Create virtual environment
python3 -m venv venv

# 2. Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create .env file
cp .env.development .env
```

#### Step 3: Run the Application

```bash
# Using Makefile (if available)
make dev

# Or directly with uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 🧪 Testing the API

### 1. Check Health Status

```bash
curl http://localhost:8000/health
```

### 2. Test OTP Authentication (Development Mode)

In development mode, the OTP is mocked (default code: `123456`).

**Step 1: Request OTP**
```bash
curl -X POST http://localhost:8000/api/v1/auth/phone/send-otp \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+1234567890"
  }'
```

**Step 2: Verify OTP**
```bash
curl -X POST http://localhost:8000/api/v1/auth/phone/verify-otp \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+1234567890",
    "otp_code": "123456",
    "user_type": "consumer",
    "full_name": "Test User"
  }'
```

You'll receive JWT tokens:
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### 3. Test Authenticated Endpoint

Use the access token from step 2:

```bash
curl -X GET http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 4. Access Interactive API Docs

Open your browser and go to:
- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc

You can test all endpoints directly from the browser!

## 🔧 Configuration

### Environment Variables

The `.env` file contains all configuration. Key variables:

```env
# Development mode
ENVIRONMENT=development
DEBUG=True

# Mock OTP (no Twilio required for development)
MOCK_OTP_ENABLED=True
MOCK_OTP_CODE=123456

# Database
MONGODB_URL=mongodb://localhost:27017
MONGODB_DB_NAME=vehicle_marketplace_dev

# JWT Secret (change in production!)
JWT_SECRET_KEY=dev-secret-key-change-in-production
```

### Production Configuration

For production deployment:

1. Set `ENVIRONMENT=production`
2. Set `DEBUG=False`
3. Set `MOCK_OTP_ENABLED=False`
4. Configure real Twilio credentials
5. Use a strong `JWT_SECRET_KEY`
6. Use MongoDB Atlas or production MongoDB instance

## 📝 Common Commands

### Docker Commands

```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# View logs
docker-compose logs -f api

# Restart API
docker-compose restart api

# Rebuild images
docker-compose build
```

### Development Commands (with Makefile)

```bash
# Install dependencies
make install

# Run development server
make dev

# Format code
make format

# Run tests
make test

# Clean cache
make clean
```

## 🐛 Troubleshooting

### Issue: MongoDB Connection Error

**Solution 1** (Docker): Make sure MongoDB container is running
```bash
docker-compose ps
docker-compose logs mongodb
```

**Solution 2** (Local): Ensure MongoDB is running
```bash
# macOS
brew services list | grep mongodb

# Linux
sudo systemctl status mongod

# Start if not running
brew services start mongodb-community@7.0  # macOS
sudo systemctl start mongod  # Linux
```

### Issue: Port 8000 Already in Use

```bash
# Find and kill process using port 8000
lsof -ti:8000 | xargs kill -9  # macOS/Linux
netstat -ano | findstr :8000  # Windows
```

### Issue: Import Errors

Make sure virtual environment is activated and dependencies are installed:
```bash
source venv/bin/activate  # Activate venv
pip install -r requirements.txt  # Reinstall dependencies
```

### Issue: Docker Build Fails

```bash
# Clear Docker cache and rebuild
docker-compose down
docker system prune -a
docker-compose build --no-cache
docker-compose up -d
```

## 📚 Next Steps

1. **Explore the API**: Visit http://localhost:8000/api/v1/docs
2. **Create test users**: Use different user types (consumer, vendor, broker)
3. **Test product listings**: Create and search for products
4. **Try chat functionality**: Create conversations between users
5. **Review the code**: Check out the well-documented code in `app/` directory

## 🔐 User Roles

The system supports 5 user types:

1. **consumer**: End users searching for products/services
2. **vendor**: Sellers offering products/services
3. **broker**: Intermediaries connecting consumers and vendors
4. **admin**: System administrators
5. **super_admin**: Super administrators with full access

## 📖 Additional Resources

- [API Documentation](http://localhost:8000/api/v1/docs)
- [Main README](README.md)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [MongoDB Motor Documentation](https://motor.readthedocs.io/)

## 💡 Tips

1. **Use Postman/Thunder Client**: Import the API endpoints for easier testing
2. **Enable Auto-Reload**: Development mode has auto-reload enabled
3. **Check Logs**: Application logs are in `logs/` directory
4. **Database GUI**: Use MongoDB Compass for database visualization

---

**Need Help?** 
- Check the logs: `docker-compose logs -f api` or `logs/app.log`
- Review the API docs: http://localhost:8000/api/v1/docs
- Create an issue in the repository

**Happy Coding! 🎉**

