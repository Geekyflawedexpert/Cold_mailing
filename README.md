# Cold Mailing App for Research Opportunities

AI-powered cold email sender for reaching out to professors at IIT Bombay for research collaboration opportunities using IITB SSO credentials.

## Features

🤖 **AI-Powered Personalization** - Uses Google Gemini AI to generate personalized emails based on professor's research interests  
📧 **SMTP Integration** - Sends emails via IIT Bombay SSO (smtp-auth.iitb.ac.in)  
📎 **Resume Attachment** - Automatically attaches your resume to each email  
🚨 **Safety Limits** - Hard failsafe of 300 emails per day with rate limiting  
📊 **CSV-Based** - Easy professor database management via CSV file  
🎯 **Technical Focus** - Tailored for reaching out to DS/AI professors with technical language  
✅ **Professor Database** - Store professor details (name, email, research interests)  
✅ **Email Tracking** - Track sent emails and campaigns  
✅ **Local Development** - No deployment needed, runs on your machine  

## Project Structure

```
Cold_mailing/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── email_service.py     # SMTP service
│   ├── database.py          # SQLAlchemy models
│   ├── config.py            # Configuration
│   └── .env                 # Environment variables (NOT in git)
├── ai_bulk_send.py          # AI-powered bulk sender (MAIN SCRIPT)
├── send_email.py            # Simple email sender
├── bulk_send.py             # Basic bulk sender
├── professors.csv           # Professor database (NOT in git)
├── resume.pdf               # Your resume (NOT in git)
└── README.md
```

## Setup Instructions

### Prerequisites

- Python 3.12+
- IIT Bombay SSO credentials
- Google Gemini API key

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd Cold_mailing
```

2. Create virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate  # On macOS/Linux
```

3. Install dependencies:
```bash
pip install fastapi uvicorn python-dotenv sqlalchemy pydantic aiosmtplib google-generativeai
```

4. Configure environment variables - Create `backend/.env`:
```env
# SMTP Configuration
SMTP_SERVER=smtp-auth.iitb.ac.in
SMTP_PORT=587
SSO_EMAIL=your.email@iitb.ac.in
SSO_TOKEN=your_sso_token_here

# Sender Information
SENDER_NAME=Your Name
SENDER_ROLL_NO=Your_Roll_No
SENDER_DEPARTMENT=Your_Department

# AI Configuration
GEMINI_API_KEY=your_gemini_api_key_here
```

5. Add your resume:
   - Place your resume as `resume.pdf` in the project root

6. Create professor database:
   - Create `professors.csv` with columns: `name`, `email`, `research_interests`

## Usage

### Send AI-Powered Bulk Emails (Main Script)

```bash
python ai_bulk_send.py
```

This script:
- Generates personalized emails using Gemini AI
- Connects Economics background with DS/AI research
- Uses technical language tailored for DS/AI professors
- Automatic rate limiting (4 seconds between emails)
- Hard limit of 300 emails per day

### API Backend (Optional)

Start the FastAPI server:
```bash
cd backend
uvicorn main:app --reload
```

Access at: http://localhost:8000

## Safety Features

✅ **Hard Failsafe**: Maximum 300 emails per day (enforced with assert)  
✅ **Rate Limiting**: 4-second delay between emails  
✅ **Confirmation Required**: Asks for user confirmation before sending  
✅ **Fallback Template**: Uses template if AI generation fails

## Email Customization

The AI generates emails that:
- Use technical terminology appropriate for DS/AI professors
- Highlight intersection of Economics and ML/AI
- Reference specific skills (Python, R, econometrics, causal inference)
- Demonstrate understanding of their research domain
- Emphasize quantitative and computational skills

## Important Notes

⚠️ **Security**: 
- Never commit `.env` file to git (contains SSO credentials and API keys)
- Never commit `resume.pdf` or `professors.csv` (personal data)
- Get SSO token from: IIT Bombay SSO Portal

⚠️ **Email Limits**:
- Hard limit: 300 emails/day
- Rate limit: 4 seconds between emails
- Respect professors' time - quality over quantity

## License

For personal use only.
```bash
curl -X POST "http://localhost:8000/api/emails/send" \
  -H "Content-Type: application/json" \
  -d '{
    "professor_id": 1,
    "subject": "Research Collaboration Opportunity",
    "body": "Dear Dr. John Doe,\n\nI am interested in joining your research group..."
  }'
```

### 4. Bulk Send to Multiple Professors

```bash
curl -X POST "http://localhost:8000/api/emails/bulk-send" \
  -H "Content-Type: application/json" \
  -d '{
    "campaign_id": 1,
    "template": "Dear {professor_name},\n\nI am interested in your research on {research_interests}...",
    "professor_ids": [1, 2, 3]
  }'
```

## Email Template Variables

Use these variables in your email templates - they'll be auto-replaced:

- `{professor_name}` - Professor's name
- `{research_interests}` - Research interests
- `{department}` - Department

Example template:
```
Dear {professor_name},

I'm interested in your research on {research_interests} in the {department}.
I would love to discuss collaboration opportunities.

Best regards,
[Your Name]
```

## Important Notes

⚠️ **Gmail Limits**: Gmail allows ~500 emails/day. Respect this limit.  
⚠️ **Be Professional**: Write thoughtful, personalized emails.  
⚠️ **IITB Policy**: Follow your institute's email policy.  
⚠️ **Unsubscribe**: Include a way for professors to opt-out.  

## Environment Variables

Copy `.env.example` to `.env` and configure:

```bash
cp .env.example .env
```

Edit `.env` if needed:
```
DEBUG=True
GMAIL_CREDENTIALS_FILE=credentials.json
GMAIL_TOKEN_FILE=token.json
```

## Troubleshooting

**Q: "credentials.json not found"**  
A: Download it from Google Cloud Console and place it in `/backend` directory.

**Q: OAuth pop-up not appearing?**  
A: Run with `--no-browser` flag and follow the link manually.

**Q: "Invalid authentication credentials"**  
A: Delete `token.json` and run again to re-authenticate.

## Next Steps

1. ✅ Backend API setup (done!)
2. 📝 Build a simple web UI (coming next)
3. 📊 Add email tracking & analytics
4. ⏰ Implement scheduled sending
5. 🤖 Add follow-up automation

## License

Personal use only. Do not republish or deploy publicly without proper authorization.

---

**Need help?** Check the API docs at `http://localhost:8000/docs` (Swagger UI)
