#!/usr/bin/env python3
"""
AI-Powered Cold Email Sender
Uses Gemini AI to generate personalized emails based on professor's research
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
import os
from pathlib import Path
import csv
import time
import json
import urllib.request
import urllib.error

# Load environment variables
env_path = Path(__file__).parent / "backend" / ".env"
load_dotenv(env_path)

# Configuration
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp-auth.iitb.ac.in")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SSO_EMAIL = os.getenv("SSO_EMAIL")
SSO_PASSWORD = os.getenv("SSO_PASSWORD")
SSO_TOKEN = os.getenv("SSO_TOKEN")
SENDER_NAME = os.getenv("SENDER_NAME", "Abhav Singh")
SENDER_ROLL_NO = os.getenv("SENDER_ROLL_NO", "23B3035")
SENDER_DEPARTMENT = os.getenv("SENDER_DEPARTMENT", "Economics")
SENDER_PHONE = os.getenv("SENDER_PHONE")
SENDER_WEBSITE = "https://geekyflawedexpert.github.io"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Ollama settings (local LLM) - preferred when Gemini quota is exhausted
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")
USE_OLLAMA = os.getenv("USE_OLLAMA", "true").lower() in ("1", "true", "yes")

# Resume path
RESUME_PATH = "/Users/abhav/Cold_mailing/resume.pdf"

# Email limits
MAX_EMAILS_PER_DAY = 300

# Sent emails log file
SENT_LOG_FILE = Path(__file__).parent / "sent_emails.csv"


def log_sent_email(prof_name, prof_email, research_interests, success, error_msg=""):
    """Log sent email to CSV file for tracking"""
    import csv
    from datetime import datetime
    
    file_exists = os.path.exists(SENT_LOG_FILE)
    
    with open(SENT_LOG_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        # Write header if file is new
        if not file_exists:
            writer.writerow(['Timestamp', 'Professor', 'Email', 'Research', 'Status', 'Error'])
        
        # Write log entry
        writer.writerow([
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            prof_name,
            prof_email,
            research_interests,
            'SUCCESS' if success else 'FAILED',
            error_msg
        ])


def _generate_via_ollama(prompt: str) -> str:
    """Send prompt to Ollama HTTP API and return text output.

    This is a best-effort parser: Ollama can return streaming or JSON. We try to
    parse JSON then fallback to raw text.
    """
    try:
        payload = {
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "temperature": 0.2
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(f"{OLLAMA_URL.rstrip('/')}/api/generate", data=data,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            # Try parse JSON
            try:
                j = json.loads(raw)
                # common fields
                for key in ("text", "result", "output", "generated_text", "content"):
                    if key in j:
                        return j[key]
                if "choices" in j and isinstance(j["choices"], list) and j["choices"]:
                    c = j["choices"][0]
                    if isinstance(c, dict):
                        return c.get("text") or c.get("message") or c.get("content") or json.dumps(c)
                # fallback to raw
                return raw
            except Exception:
                return raw
    except urllib.error.HTTPError as he:
        raise
    except Exception as e:
        raise


def generate_personalized_email_with_ai(prof_name, research_interests):
    """Generate email using Ollama (preferred). Falls back to template on any failure."""

    # Build the same prompt we used previously
    prompt = f"""
Write a highly personalized, curious, and engaging cold email from an Economics student to a DS/AI professor.

Student Information:
- Name: {SENDER_NAME}
- Roll Number: {SENDER_ROLL_NO}
- Department: {SENDER_DEPARTMENT}
- University: IIT Bombay
- Email: {SSO_EMAIL}
- Portfolio Website: {SENDER_WEBSITE}

Professor Information:
- Name: Prof. {prof_name}
- Research Interests: {research_interests}

CRITICAL STYLE REQUIREMENTS:
1. Start with genuine curiosity: open with a specific question, observation, or insight about their research (NOT "I hope this finds you well").
2. Be conversational & human: write like a real person, not a robot. Use contractions, natural phrasing. Sound excited, curious.
3. Show you've done homework: reference specific aspects of their research. Demonstrate understanding.
4. Personal connection: explain WHY you're genuinely interested. What specific problem or question intrigues you?
5. Make it catchy: first line should hook them - be intriguing, curious, or insightful about their work.
6. Economics meets AI angle: connect econometric thinking/causal inference to their AI work naturally and conversationally.
7. Be humble but confident: "I've been thinking about...", "What fascinates me...", "I'm curious how..."
8. Technical but natural: mention ML/AI concepts, Python/R, statistical modeling - but weave them into the narrative naturally.
9. Portfolio integration: reference {SENDER_WEBSITE} naturally ("I've been working on some projects...", "You can check out...")
10. Concise: 180-220 words max. Every sentence should add value.

FORMAT: HTML with <p> tags, NO subject line, end with a casual but professional signature

TONE: Curious grad student passionate about research, NOT job applicant or salesperson. Sound human, engaged, intellectually curious.
"""

    try:
        if USE_OLLAMA:
            print(f"  🤖 Generating personalized email with Ollama ({OLLAMA_MODEL})...")
            email_html = _generate_via_ollama(prompt)
        else:
            # If Ollama disabled, fall back to template
            raise RuntimeError("Ollama disabled")

        # Clean up markdown/code fences if present
        email_html = email_html.replace("```html", "").replace("```", "").strip()

        # Ensure signature present
        if SENDER_NAME not in email_html[-200:]:
            signature = f"""
            <p>Best regards,<br>
            <strong>{SENDER_NAME}</strong><br>
            {SENDER_DEPARTMENT}<br>
            IIT Bombay<br>
            Roll No: {SENDER_ROLL_NO}<br>
            Portfolio: <a href=\"{SENDER_WEBSITE}\">{SENDER_WEBSITE}</a><br>
            Email: {SSO_EMAIL}</p>
            """
            email_html += signature

        return f"<html><body>{email_html}</body></html>"

    except Exception as e:
        print(f"  ⚠️  AI generation failed (Ollama): {e}")
        print(f"  📝 Using fallback template...")
        return create_fallback_template(prof_name, research_interests)


def create_fallback_template(prof_name, research_interests):
    """Fallback template - more personal and curious"""
    
    return f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6;">
            <p>Dear Prof. {prof_name},</p>
            
            <p>I've been diving into <strong>{research_interests}</strong> lately, and something keeps nagging at me: 
            how do we bridge the gap between traditional econometric causal inference and modern ML methods? Your 
            work seems to tackle exactly this kind of challenge.</p>
            
            <p>Here's what fascinates me—as an Economics student at IIT Bombay, I'm constantly wrestling with 
            questions about causality vs. prediction. I've been working with regression models and time-series 
            analysis (you can check out some of my projects at <a href="{SENDER_WEBSITE}">{SENDER_WEBSITE}</a>), 
            but I'm curious how techniques from <strong>{research_interests}</strong> could reshape how we think 
            about economic data.</p>
            
            <p>I'm particularly interested in the intersection of behavioral patterns and computational methods. 
            My Economics background gives me a different lens on data—thinking in terms of incentives, equilibria, 
            and policy implications—which I think could complement technical ML approaches.</p>
            
            <p>Would you be open to a brief conversation about your research? I'd love to learn more about your 
            work and explore if there's a way I could contribute, even in a small capacity. I've attached my 
            resume for context.</p>
            
            <p>Thanks for taking the time to read this!</p>
            
            <p>Best,<br>
            <strong>{SENDER_NAME}</strong><br>
            Economics, IIT Bombay | Roll No: {SENDER_ROLL_NO}<br>
            Portfolio: <a href="{SENDER_WEBSITE}">{SENDER_WEBSITE}</a><br>
            {SSO_EMAIL}</p>
        </body>
    </html>
    """


def send_email_with_resume(prof_name, prof_email, research_interests, use_ai=True):
    """Send personalized email with resume attachment"""
    
    try:
        # Create message
        msg = MIMEMultipart("alternative")
        msg["From"] = f"{SENDER_NAME} <{SSO_EMAIL}>"
        msg["To"] = prof_email
        msg["Subject"] = f"Research Opportunity Inquiry - {SENDER_NAME}, IIT Bombay"
        
        # Generate email body (with AI or fallback)
        if use_ai and GEMINI_API_KEY:
            body = generate_personalized_email_with_ai(prof_name, research_interests)
        else:
            body = create_fallback_template(prof_name, research_interests)
        
        html_part = MIMEText(body, "html")
        msg.attach(html_part)
        
        # Attach resume
        if os.path.exists(RESUME_PATH):
            with open(RESUME_PATH, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename={SENDER_NAME.replace(' ', '_')}_Resume.pdf"
                )
                msg.attach(part)
            print(f"  📎 Resume attached")
        else:
            print(f"  ⚠️  Warning: Resume not found")
        
        # Connect and send
        print(f"  🔗 Connecting to SMTP...")
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            
            # Authenticate with SSO token
            if SSO_TOKEN:
                server.login(SSO_EMAIL, SSO_TOKEN)
            else:
                server.login(SSO_EMAIL, SSO_PASSWORD)
            
            server.send_message(msg)
        
        print(f"  ✅ Email sent successfully!")
        
        # Log sent email
        log_sent_email(prof_name, prof_email, research_interests, True)
        return True
        
    except Exception as e:
        print(f"  ❌ Failed: {str(e)}")
        log_sent_email(prof_name, prof_email, research_interests, False, str(e))
        return False


def load_professors_from_excel(excel_file):
    """Load professor data from Excel file"""
    professors = []
    
    try:
        import pandas as pd
        
        # Read Excel file
        df = pd.read_excel(excel_file)
        
        # Map columns: people-entry = name, people-entry 3 = email, 
        # people-research + people-research 2 = research interests
        # people-research href = portfolio/website link
        
        for idx, row in df.iterrows():
            name = row.get('people-entry', '')
            email = row.get('people-entry 3', '')
            research1 = row.get('people-research', '')
            research2 = row.get('people-research 2', '')
            link = row.get('people-research href', '')
            
            # Skip if name or email is missing
            if pd.isna(name) or pd.isna(email) or not email:
                continue
            
            # Combine research interests
            research_interests = []
            if pd.notna(research1) and research1:
                research_interests.append(str(research1))
            if pd.notna(research2) and research2:
                research_interests.append(str(research2))
            
            research_text = ', '.join(research_interests) if research_interests else 'Research and Academia'
            
            professors.append({
                'name': str(name).strip(),
                'email': str(email).strip(),
                'research_interests': research_text,
                'link': str(link) if pd.notna(link) else ''
            })
        
        print(f"✅ Loaded {len(professors)} professors from Excel")
        return professors
        
    except FileNotFoundError:
        print(f"❌ Excel file not found: {excel_file}")
        return []
    except Exception as e:
        print(f"❌ Error reading Excel file: {str(e)}")
        return []


def create_sample_csv(csv_file):
    """Create sample CSV"""
    sample_data = [
        {
            'name': 'Dr. Sample Professor',
            'email': 'abhavsingh001@gmail.com',  # Your email for testing
            'research_interests': 'Behavioral Economics, Game Theory, Development Economics'
        }
    ]
    
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['name', 'email', 'research_interests'])
        writer.writeheader()
        writer.writerows(sample_data)


def main():
    print("=" * 70)
    print("🤖 AI-Powered Cold Email Sender (Gemini)")
    print("=" * 70)
    print()
    
    # Check API key
    if not GEMINI_API_KEY:
        print("⚠️  Warning: GEMINI_API_KEY not found in .env")
        print("AI generation will be skipped, using fallback template")
        use_ai = False
    else:
        print(f"✅ Gemini API configured")
        use_ai = True
    
    # Check credentials
    if not SSO_EMAIL or (not SSO_TOKEN and not SSO_PASSWORD):
        print("❌ Error: Email credentials not configured")
        return
    
    # Check resume
    if not os.path.exists(RESUME_PATH):
        print(f"⚠️  Resume not found at {RESUME_PATH}")
    else:
        print(f"✅ Resume found: {RESUME_PATH}")
    
    print()
    
    # Excel file
    excel_file = Path(__file__).parent / "Book.xlsx"
    
    if not os.path.exists(excel_file):
        print(f"❌ Error: Book.xlsx not found at {excel_file}")
        print("Please place your Book.xlsx file in the project directory.")
        return
    
    # Load professors from Excel
    print(f"📖 Loading professors from Book.xlsx...")
    all_professors = load_professors_from_excel(excel_file)
    
    if not all_professors:
        print("❌ No valid professors found in Excel file!")
        print("Make sure the file has 'people-entry' (name) and 'people-entry 3' (email) columns.")
        return
    
    # Skip first 3 (already sent)
    SKIP_FIRST = 3
    print(f"⏭️  Skipping first {SKIP_FIRST} professors (already sent)")
    professors = all_professors[SKIP_FIRST:]
    
    print(f"📊 Total professors in file: {len(all_professors)}")
    print(f"📊 After skipping first {SKIP_FIRST}: {len(professors)} remaining")
    
    # HARD FAILSAFE: Enforce 300 email limit
    if len(professors) > MAX_EMAILS_PER_DAY:
        print(f"🚨 FAILSAFE TRIGGERED: {len(professors)} professors remaining, but HARD LIMIT is {MAX_EMAILS_PER_DAY} emails/day")
        print(f"📊 Automatically limiting to first {MAX_EMAILS_PER_DAY} professors")
        professors = professors[:MAX_EMAILS_PER_DAY]
        print(f"✅ Failsafe applied: Will send to exactly {len(professors)} professors")
    
    # Double-check failsafe
    assert len(professors) <= MAX_EMAILS_PER_DAY, f"FAILSAFE ERROR: Cannot send more than {MAX_EMAILS_PER_DAY} emails!"
    
    print()
    print(f"📧 Ready to send {len(professors)} emails")
    print(f"From: {SSO_EMAIL}")
    print(f"AI: {'Enabled (Gemini)' if use_ai else 'Disabled (Using template)'}")
    print(f"Daily limit: {MAX_EMAILS_PER_DAY}")
    print()
    
    # Confirm
    response = input("Proceed? (yes/no): ").strip().lower()
    if response != 'yes':
        print("Aborted.")
        return
    
    print()
    print("=" * 70)
    print("Sending emails...")
    print("=" * 70)
    
    # Send emails
    sent_count = 0
    failed_count = 0
    
    for i, prof in enumerate(professors, 1):
        print(f"\n[{i}/{len(professors)}] Prof. {prof['name']} ({prof['email']})")
        
        success = send_email_with_resume(
            prof['name'],
            prof['email'],
            prof['research_interests'],
            use_ai=use_ai
        )
        
        if success:
            sent_count += 1
        else:
            failed_count += 1
        
        # Wait between emails
        if i < len(professors):
            wait_time = 4  # 4 seconds to avoid spam filters
            print(f"  ⏳ Waiting {wait_time} seconds...")
            time.sleep(wait_time)
    
    # Summary
    print()
    print("=" * 70)
    print("📊 Summary:")
    print(f"✅ Sent: {sent_count}")
    print(f"❌ Failed: {failed_count}")
    print(f"📧 Total: {len(professors)}")
    print("=" * 70)


if __name__ == "__main__":
    main()
