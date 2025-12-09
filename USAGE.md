# Quick Start Guide

## 🚀 Running the Server

**Option 1: Using the startup script**
```bash
./start_server.sh
```

**Option 2: Manual start**
```bash
cd backend
/Users/abhav/Cold_mailing/.venv/bin/python main.py
```

The server will run on `http://localhost:8000`

---

## 📝 Next Steps

### 1. **Test the API** (open in browser or use curl)

- Health Check: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Status: http://localhost:8000/api/status

### 2. **Add Professors**

**Option A: Using the Swagger UI**
1. Go to http://localhost:8000/docs
2. Click on `POST /api/professors/`
3. Click "Try it out"
4. Enter professor data:
```json
{
  "name": "Dr. John Doe",
  "email": "john.doe@iitb.ac.in",
  "department": "Computer Science",
  "research_interests": "Machine Learning, AI"
}
```

**Option B: Using curl**
```bash
curl -X POST "http://localhost:8000/api/professors/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Dr. John Doe",
    "email": "john.doe@iitb.ac.in",
    "department": "Computer Science",
    "research_interests": "Machine Learning, AI"
  }'
```

### 3. **Create an Email Campaign**

```bash
curl -X POST "http://localhost:8000/api/campaigns/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Winter Research 2025",
    "template": "Dear {professor_name},\n\nI am interested in your research on {research_interests}...\n\nBest regards"
  }'
```

### 4. **Send a Test Email**

```bash
curl -X POST "http://localhost:8000/api/emails/send" \
  -H "Content-Type: application/json" \
  -d '{
    "professor_id": 1,
    "subject": "Research Collaboration Opportunity",
    "body": "<p>Dear Dr. John Doe,</p><p>I am interested in joining your research group...</p>"
  }'
```

### 5. **Bulk Send to Multiple Professors**

```bash
curl -X POST "http://localhost:8000/api/emails/bulk-send" \
  -H "Content-Type: application/json" \
  -d '{
    "campaign_id": 1,
    "template": "Dear {professor_name},\n\nI am interested in your research on {research_interests} in the {department} department...",
    "professor_ids": [1, 2, 3]
  }'
```

---

## 🔑 Available API Endpoints

### Professors
- `POST /api/professors/` - Add a professor
- `GET /api/professors/` - List all professors
- `GET /api/professors/{id}` - Get specific professor
- `POST /api/professors/bulk-upload` - Upload multiple professors
- `DELETE /api/professors/{id}` - Delete professor

### Campaigns
- `POST /api/campaigns/` - Create campaign
- `GET /api/campaigns/` - List all campaigns
- `GET /api/campaigns/{id}` - Get campaign details

### Emails
- `POST /api/emails/send` - Send single email
- `POST /api/emails/bulk-send` - Send bulk emails
- `GET /api/emails/sent` - View sent emails
- `GET /api/emails/campaign/{id}` - View campaign emails
- `GET /api/emails/statistics` - Email stats

---

## 📊 Example Workflow

1. **Start the server** → `./start_server.sh`
2. **Add professors** → Use CSV or API
3. **Create email template** → Create campaign
4. **Test with one professor** → Send single email
5. **Send to everyone** → Bulk send
6. **Track responses** → Check statistics

---

## 🛠️ Troubleshooting

**Port already in use?**
```bash
lsof -ti:8000 | xargs kill -9
```

**Check if server is running:**
```bash
curl http://localhost:8000
```

**View API documentation:**
Open http://localhost:8000/docs in your browser
