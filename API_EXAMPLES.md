# 📡 API Examples

Complete API request examples for the Vehicle Marketplace API.

## Table of Contents
1. [Authentication](#authentication)
2. [User Management](#user-management)
3. [Products](#products)
4. [Services](#services)
5. [Chat](#chat)

---

## Authentication

### 1. Mobile OTP Login

#### Send OTP
```bash
curl -X POST http://localhost:8000/api/v1/auth/phone/send-otp \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+1234567890"
  }'
```

**Response:**
```json
{
  "success": true,
  "message": "OTP sent successfully",
  "phone_number": "+1234567890",
  "expires_in": 300
}
```

**Development Note:** In development mode, the OTP code is `123456` (configurable in `.env`)

#### Verify OTP & Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/phone/verify-otp \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+1234567890",
    "otp_code": "123456",
    "user_type": "consumer",
    "full_name": "John Doe"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

### 2. Google OAuth Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/google \
  -H "Content-Type: application/json" \
  -d '{
    "id_token": "YOUR_GOOGLE_ID_TOKEN",
    "user_type": "consumer"
  }'
```

### 3. Apple Sign In

```bash
curl -X POST http://localhost:8000/api/v1/auth/apple \
  -H "Content-Type: application/json" \
  -d '{
    "id_token": "YOUR_APPLE_ID_TOKEN",
    "user_type": "vendor",
    "email": "user@example.com",
    "full_name": "Jane Smith"
  }'
```

### 4. Refresh Access Token

```bash
curl -X POST http://localhost:8000/api/v1/auth/refresh \
  -H "Content-Type: application/json" \
  -d '{
    "refresh_token": "YOUR_REFRESH_TOKEN"
  }'
```

---

## User Management

### Get Current User Profile

```bash
curl -X GET http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response:**
```json
{
  "id": "user_1234567890_+1234567890",
  "email": null,
  "phone_number": "+1234567890",
  "full_name": "John Doe",
  "user_type": "consumer",
  "profile_picture": null,
  "is_active": true,
  "is_verified": true,
  "created_at": "2024-01-15T10:30:00"
}
```

### Update User Profile

```bash
curl -X PUT http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "full_name": "John Updated Doe",
    "email": "john@example.com",
    "address": "123 Main Street",
    "city": "New York",
    "state": "NY",
    "zip_code": "10001"
  }'
```

### Get User by ID

```bash
curl -X GET http://localhost:8000/api/v1/users/USER_ID \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### List All Users (Admin Only)

```bash
curl -X GET "http://localhost:8000/api/v1/users/?skip=0&limit=20&user_type=vendor" \
  -H "Authorization: Bearer ADMIN_ACCESS_TOKEN"
```

---

## Products

### Create Product (Vendor/Broker Only)

```bash
curl -X POST http://localhost:8000/api/v1/marketplace/products \
  -H "Authorization: Bearer VENDOR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Premium Leather Seat Cover Set",
    "description": "High-quality genuine leather seat covers for Honda Civic. Custom fit with easy installation. Available in black, brown, and beige colors.",
    "category": "seat_covers",
    "price": 149.99,
    "vehicle_make": "Honda",
    "vehicle_model": "Civic",
    "vehicle_year": 2020,
    "stock_quantity": 15,
    "images": [
      "https://example.com/images/seat-cover-1.jpg",
      "https://example.com/images/seat-cover-2.jpg"
    ],
    "is_active": true
  }'
```

**Response:**
```json
{
  "id": "prod_1234567890_vendor_id",
  "vendor_id": "vendor_id",
  "vendor_name": "Auto Parts Store",
  "name": "Premium Leather Seat Cover Set",
  "description": "High-quality genuine leather seat covers...",
  "category": "seat_covers",
  "price": 149.99,
  "vehicle_make": "Honda",
  "vehicle_model": "Civic",
  "vehicle_year": 2020,
  "images": ["https://example.com/images/seat-cover-1.jpg"],
  "stock_quantity": 15,
  "is_active": true,
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Search Products (Public)

**Basic Search:**
```bash
curl -X GET "http://localhost:8000/api/v1/marketplace/products/search?query=seat+cover"
```

**Advanced Search:**
```bash
curl -X GET "http://localhost:8000/api/v1/marketplace/products/search?query=leather&category=seat_covers&vehicle_model=Civic&min_price=50&max_price=200&page=1&limit=20"
```

**Filter by Vehicle:**
```bash
curl -X GET "http://localhost:8000/api/v1/marketplace/products/search?vehicle_make=Honda&vehicle_model=Civic"
```

### Get Product by ID

```bash
curl -X GET http://localhost:8000/api/v1/marketplace/products/PRODUCT_ID
```

### Update Product (Owner Only)

```bash
curl -X PUT http://localhost:8000/api/v1/marketplace/products/PRODUCT_ID \
  -H "Authorization: Bearer VENDOR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "price": 129.99,
    "stock_quantity": 20,
    "is_active": true
  }'
```

### Delete Product (Soft Delete)

```bash
curl -X DELETE http://localhost:8000/api/v1/marketplace/products/PRODUCT_ID \
  -H "Authorization: Bearer VENDOR_ACCESS_TOKEN"
```

---

## Services

### Create Service (Vendor/Broker Only)

```bash
curl -X POST http://localhost:8000/api/v1/marketplace/services \
  -H "Authorization: Bearer VENDOR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Full Car Detailing Service",
    "description": "Complete interior and exterior detailing including wash, wax, vacuum, and tire shine. Makes your car look brand new!",
    "category": "cleaning",
    "price": 199.99,
    "duration_minutes": 180,
    "vehicle_make": "Honda",
    "vehicle_model": "Civic",
    "images": [
      "https://example.com/images/detailing-1.jpg"
    ],
    "is_active": true
  }'
```

### Search Services

```bash
curl -X GET "http://localhost:8000/api/v1/marketplace/services/search?category=maintenance&vehicle_model=Accord&page=1&limit=20"
```

---

## Chat

### Create Conversation

**Consumer initiating conversation with Vendor:**
```bash
curl -X POST http://localhost:8000/api/v1/chat/conversations \
  -H "Authorization: Bearer CONSUMER_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "participant_id": "VENDOR_USER_ID",
    "initial_message": "Hi! I am interested in your leather seat covers for Honda Civic 2020. Are they still available?"
  }'
```

**Response:**
```json
{
  "id": "conv_1234567890_consumer_id_vendor_id",
  "consumer_id": "consumer_id",
  "consumer_name": "John Doe",
  "vendor_id": "vendor_id",
  "vendor_name": "Auto Parts Store",
  "last_message": "Hi! I am interested in your leather seat covers...",
  "last_message_at": "2024-01-15T10:30:00",
  "unread_count": 0,
  "created_at": "2024-01-15T10:30:00",
  "updated_at": "2024-01-15T10:30:00"
}
```

### Get All Conversations

```bash
curl -X GET "http://localhost:8000/api/v1/chat/conversations?page=1&limit=20" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

**Response:**
```json
{
  "conversations": [
    {
      "id": "conv_1234567890",
      "consumer_id": "consumer_id",
      "consumer_name": "John Doe",
      "vendor_id": "vendor_id",
      "vendor_name": "Auto Parts Store",
      "last_message": "Thank you for your interest!",
      "last_message_at": "2024-01-15T11:00:00",
      "unread_count": 2,
      "created_at": "2024-01-15T10:30:00",
      "updated_at": "2024-01-15T11:00:00"
    }
  ],
  "total": 5,
  "page": 1,
  "limit": 20
}
```

### Get Messages in Conversation

```bash
curl -X GET "http://localhost:8000/api/v1/chat/conversations/CONVERSATION_ID/messages?page=1&limit=50" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### Send Message

```bash
curl -X POST http://localhost:8000/api/v1/chat/messages \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "conversation_id": "CONVERSATION_ID",
    "receiver_id": "RECEIVER_USER_ID",
    "message_type": "text",
    "content": "Yes, they are available! Would you like to visit our store or should we arrange delivery?"
  }'
```

**Response:**
```json
{
  "id": "msg_1234567890_sender_id",
  "conversation_id": "conv_id",
  "sender_id": "sender_id",
  "receiver_id": "receiver_id",
  "message_type": "text",
  "content": "Yes, they are available!...",
  "attachment_url": null,
  "is_read": false,
  "created_at": "2024-01-15T11:05:00"
}
```

---

## Complete User Flow Example

### Scenario: Consumer searching for and purchasing seat covers

#### 1. Consumer Registration & Login

```bash
# Send OTP
curl -X POST http://localhost:8000/api/v1/auth/phone/send-otp \
  -H "Content-Type: application/json" \
  -d '{"phone_number": "+1234567890"}'

# Verify OTP
curl -X POST http://localhost:8000/api/v1/auth/phone/verify-otp \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+1234567890",
    "otp_code": "123456",
    "user_type": "consumer",
    "full_name": "Sarah Johnson"
  }'

# Save the access_token from response
export CONSUMER_TOKEN="eyJhbGci..."
```

#### 2. Search for Products

```bash
# Search for seat covers for Honda Civic
curl -X GET "http://localhost:8000/api/v1/marketplace/products/search?query=seat+cover&vehicle_model=Civic&max_price=200"

# Save a product_id and vendor_id from results
export PRODUCT_ID="prod_123"
export VENDOR_ID="vendor_456"
```

#### 3. View Product Details

```bash
curl -X GET "http://localhost:8000/api/v1/marketplace/products/$PRODUCT_ID"
```

#### 4. Contact Vendor via Chat

```bash
# Create conversation
curl -X POST http://localhost:8000/api/v1/chat/conversations \
  -H "Authorization: Bearer $CONSUMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"participant_id\": \"$VENDOR_ID\",
    \"initial_message\": \"Hi! I found your leather seat covers. Can you tell me more about the installation process?\"
  }"

# Save conversation_id from response
export CONVERSATION_ID="conv_789"
```

#### 5. Continue Conversation

```bash
# View messages
curl -X GET "http://localhost:8000/api/v1/chat/conversations/$CONVERSATION_ID/messages" \
  -H "Authorization: Bearer $CONSUMER_TOKEN"

# Send follow-up message
curl -X POST http://localhost:8000/api/v1/chat/messages \
  -H "Authorization: Bearer $CONSUMER_TOKEN" \
  -H "Content-Type: application/json" \
  -d "{
    \"conversation_id\": \"$CONVERSATION_ID\",
    \"receiver_id\": \"$VENDOR_ID\",
    \"message_type\": \"text\",
    \"content\": \"Great! I would like to purchase them. What are the payment options?\"
  }"
```

---

## Testing with Python Requests

```python
import requests

BASE_URL = "http://localhost:8000/api/v1"

# 1. Login
def login(phone_number, otp_code="123456"):
    # Send OTP
    response = requests.post(
        f"{BASE_URL}/auth/phone/send-otp",
        json={"phone_number": phone_number}
    )
    print(f"OTP sent: {response.json()}")
    
    # Verify OTP
    response = requests.post(
        f"{BASE_URL}/auth/phone/verify-otp",
        json={
            "phone_number": phone_number,
            "otp_code": otp_code,
            "user_type": "consumer",
            "full_name": "Test User"
        }
    )
    tokens = response.json()
    return tokens["access_token"]

# 2. Get user profile
def get_profile(access_token):
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(f"{BASE_URL}/users/me", headers=headers)
    return response.json()

# 3. Search products
def search_products(query, vehicle_model=None):
    params = {"query": query}
    if vehicle_model:
        params["vehicle_model"] = vehicle_model
    
    response = requests.get(
        f"{BASE_URL}/marketplace/products/search",
        params=params
    )
    return response.json()

# Example usage
if __name__ == "__main__":
    # Login
    token = login("+1234567890")
    print(f"Access token: {token[:20]}...")
    
    # Get profile
    profile = get_profile(token)
    print(f"User: {profile['full_name']}")
    
    # Search products
    products = search_products("seat cover", "Civic")
    print(f"Found {len(products)} products")
```

---

## Postman Collection

You can import these examples into Postman by creating a new collection and adding these requests. Make sure to:

1. Create an environment with variables:
   - `base_url`: http://localhost:8000/api/v1
   - `access_token`: (will be set after login)

2. Add this script to the OTP verify request to auto-save the token:
```javascript
var jsonData = pm.response.json();
pm.environment.set("access_token", jsonData.access_token);
```

---

## Rate Limiting (Future Enhancement)

Consider adding rate limiting for production:
- Login endpoints: 5 requests per minute
- OTP requests: 3 requests per 5 minutes per phone number
- API endpoints: 100 requests per minute per user

---

**Happy Testing! 🚀**

