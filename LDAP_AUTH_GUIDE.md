# LDAP Authentication Integration - Setup Guide

## 🔐 LDAP Authentication is Now Enabled!

Your app now requires **IITB SSO login** before accessing any features. All API endpoints (except login) are protected with JWT token authentication.

---

## 🚀 Setup Instructions

### 1. **Update `.env` File**

Add these LDAP and JWT configurations to your `.env`:

```bash
# LDAP Configuration (IITB SSO)
LDAP_SERVER=ldap://ldap.iitb.ac.in
LDAP_BASE_DN=ou=People,dc=iitb,dc=ac,dc=in
LDAP_SEARCH_FILTER=(uid={username})

# JWT Configuration (for session management)
JWT_SECRET_KEY=your-generated-secret-key-here
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=1440
```

**Important**: Replace `JWT_SECRET_KEY` with the randomly generated key from:
```bash
openssl rand -hex 32
```

### 2. **Restart the Server**

```bash
cd /Users/abhav/Cold_mailing
./start_server.sh
```

---

## 📝 How to Use (With Authentication)

### Step 1: **Login First**

Before using any API endpoint, you must log in with your IITB SSO credentials:

**Using Swagger UI** (http://localhost:8000/docs):
1. Click on `POST /api/auth/login`
2. Click "Try it out"
3. Enter your IITB credentials:
```json
{
  "username": "your_iitb_username",
  "password": "your_iitb_password"
}
```
4. Execute
5. Copy the `access_token` from the response

**Using curl**:
```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "your_username",
    "password": "your_password"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### Step 2: **Authorize in Swagger UI**

1. Click the 🔓 **Authorize** button at the top of the Swagger UI
2. Enter: `Bearer <your_access_token>`
3. Click "Authorize"
4. Now you can use all endpoints!

### Step 3: **Use Protected Endpoints**

All endpoints now require authentication:
- `/api/professors/*` - Manage professors
- `/api/campaigns/*` - Manage campaigns
- `/api/emails/*` - Send and track emails

---

## 🔑 Authentication Endpoints

### `POST /api/auth/login`
Login with IITB SSO credentials

**Request**:
```json
{
  "username": "abhav.singh",
  "password": "your_password"
}
```

**Response**:
```json
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer"
}
```

### `GET /api/auth/me`
Get current authenticated user info (requires token)

**Response**:
```json
{
  "username": "abhav.singh",
  "email": "abhav.singh@iitb.ac.in",
  "full_name": "Abhav Singh"
}
```

---

## 🛠️ Using curl with Authentication

After logging in and getting the token, use it in all requests:

```bash
# Store the token
TOKEN="your_access_token_here"

# Add a professor
curl -X POST "http://localhost:8000/api/professors/" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Dr. John Doe",
    "email": "john.doe@iitb.ac.in",
    "department": "Computer Science",
    "research_interests": "Machine Learning"
  }'

# Send email
curl -X POST "http://localhost:8000/api/emails/send" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "professor_id": 1,
    "subject": "Research Collaboration",
    "body": "Dear Professor..."
  }'
```

---

## 🔒 Security Features

✅ **LDAP Authentication** - Validates against IITB's SSO server  
✅ **JWT Tokens** - Secure session management  
✅ **Token Expiration** - Tokens expire after 24 hours (configurable)  
✅ **Protected Endpoints** - All sensitive operations require authentication  

---

## 🐛 Troubleshooting

### "Invalid credentials"
- Double-check your IITB username and password
- Make sure LDAP server is reachable: `ldap://ldap.iitb.ac.in`

### "LDAP server unavailable"
- Check your network connection
- IITB LDAP server might be down
- Verify LDAP_SERVER in `.env` is correct

### "Token expired"
- Login again to get a new token
- Tokens are valid for 24 hours by default

### Authentication not working in Swagger UI
1. Make sure to click the 🔓 **Authorize** button
2. Enter token as: `Bearer your_token_here`
3. Don't forget the word "Bearer" before the token

---

## 📊 Complete Workflow with Authentication

1. **Start server** → `./start_server.sh`
2. **Open Swagger** → http://localhost:8000/docs
3. **Login** → Use `/api/auth/login` with IITB credentials
4. **Copy token** → From login response
5. **Authorize** → Click 🔓 and paste token
6. **Use app** → All endpoints now accessible!

---

## ⚙️ Configuration Options

Edit in `.env`:

- `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` - Token lifetime (default: 1440 = 24 hours)
- `LDAP_SERVER` - IITB LDAP server URL
- `LDAP_BASE_DN` - LDAP base DN for user search
- `JWT_SECRET_KEY` - Secret key for JWT (keep this secure!)

---

**Security Note**: Never commit your `.env` file to git. The JWT secret key should be kept private!
