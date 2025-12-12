#!/usr/bin/env python3
"""
Send a test email to just ONE professor from Book.xlsx
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from dotenv import load_dotenv
import os
from pathlib import Path
import pandas as pd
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
SSO_TOKEN = os.getenv("SSO_TOKEN")
SENDER_NAME = os.getenv("SENDER_NAME", "Abhav Singh")
SENDER_ROLL_NO = os.getenv("SENDER_ROLL_NO", "23B3035")
SENDER_DEPARTMENT = os.getenv("SENDER_DEPARTMENT", "Economics")
SENDER_WEBSITE = "https://geekyflawedexpert.github.io"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Ollama settings
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama2")
USE_OLLAMA = os.getenv("USE_OLLAMA", "true").lower() in ("1", "true", "yes")
RESUME_PATH = "/Users/abhav/Cold_mailing/resume.pdf"
SENT_LOG_FILE = Path(__file__).parent / "sent_emails.csv"

def log_sent_email(prof_name, prof_email, research_interests, success, error_msg=""):
    """Log sent email to CSV file"""
    import csv
    from datetime import datetime
    
    file_exists = os.path.exists(SENT_LOG_FILE)
    
    with open(SENT_LOG_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        
        if not file_exists:
            writer.writerow(['Timestamp', 'Professor', 'Email', 'Research', 'Status', 'Error'])
        
        writer.writerow([
            datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            prof_name,
            prof_email,
            research_interests,
            'SUCCESS' if success else 'FAILED',
            error_msg
        ])

def _generate_via_ollama(prompt: str) -> str:
    try:
        payload = {"model": OLLAMA_MODEL, "prompt": prompt, "temperature": 0.2}
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(f"{OLLAMA_URL.rstrip('/')}/api/generate", data=data,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            try:
                j = json.loads(raw)
                for key in ("text", "result", "output", "generated_text", "content"):
                    if key in j:
                        return j[key]
                if "choices" in j and isinstance(j["choices"], list) and j["choices"]:
                    c = j["choices"][0]
                    if isinstance(c, dict):
                        return c.get("text") or c.get("message") or c.get("content") or json.dumps(c)
                return raw
            except Exception:
                return raw
    except Exception as e:
        raise


def generate_ai_email(prof_name, research_interests):
    """Generate personalized email using Ollama (preferred)"""
    prompt = f"""
Write a highly personalized, curious, and engaging cold email from an Economics student to a DS/AI professor.

Professor: Prof. {prof_name}
Research: {research_interests}
Student: {SENDER_NAME} ({SENDER_DEPARTMENT}, IIT Bombay)
Portfolio: {SENDER_WEBSITE}

CRITICAL STYLE REQUIREMENTS:
1. Start with genuine curiosity (not "I hope this finds you well").
2. Be conversational and human.
3. Show you've done homework; reference specific aspects of their research.
4. Make the first line catchy and curious.
5. Connect econometrics/causal inference to AI/ML where relevant.

FORMAT: HTML with <p> tags, 180-220 words.
"""
    try:
        if USE_OLLAMA:
            email_html = _generate_via_ollama(prompt)
        else:
            raise RuntimeError("Ollama disabled")

        email_html = email_html.replace("```html", "").replace("```", "").strip()

        signature = f"""
        <p>Best regards,<br>
        <strong>{SENDER_NAME}</strong><br>
        {SENDER_DEPARTMENT}, IIT Bombay<br>
        Roll No: {SENDER_ROLL_NO}<br>
        Portfolio: <a href=\"{SENDER_WEBSITE}\">{SENDER_WEBSITE}</a><br>
        Email: {SSO_EMAIL}</p>
        """

        return f"<html><body>{email_html}{signature}</body></html>"
    except Exception as e:
        print(f"⚠️  AI failed (Ollama): {e}")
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

def send_email(prof_name, prof_email, research_interests):
    """Send email with resume"""
    try:
        print(f"\n📧 Sending to: Prof. {prof_name} ({prof_email})")
        print(f"🔬 Research: {research_interests}")
        
        # Create message
        msg = MIMEMultipart("alternative")
        msg["From"] = f"{SENDER_NAME} <{SSO_EMAIL}>"
        msg["To"] = prof_email
        msg["Subject"] = f"Research Opportunity Inquiry - {SENDER_NAME}, IIT Bombay"
        
        # Generate email body
        print("🤖 Generating personalized email with AI...")
        body = generate_ai_email(prof_name, research_interests)
        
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
            print("📎 Resume attached")
        
        # Send email
        print("🔗 Connecting to SMTP...")
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SSO_EMAIL, SSO_TOKEN)
            server.send_message(msg)
        
        print("✅ Email sent successfully!")
        log_sent_email(prof_name, prof_email, research_interests, True)
        return True
        
    except Exception as e:
        print(f"❌ Failed: {str(e)}")
        log_sent_email(prof_name, prof_email, research_interests, False, str(e))
        return False

def main():
    print("=" * 70)
    print("📧 Test Email Sender - ONE Professor")
    print("=" * 70)
    
    # Load first professor from Excel
    excel_file = Path(__file__).parent / "Book.xlsx"
    
    if not os.path.exists(excel_file):
        print(f"❌ Book.xlsx not found")
        return
    
    df = pd.read_excel(excel_file)
    
    # Get first valid professor
    for idx, row in df.iterrows():
        name = row.get('people-entry', '')
        email = row.get('people-entry 3', '')
        research1 = row.get('people-research', '')
        research2 = row.get('people-research 2', '')
        
        if pd.notna(name) and pd.notna(email) and email:
            research_interests = []
            if pd.notna(research1) and research1:
                research_interests.append(str(research1))
            if pd.notna(research2) and research2:
                research_interests.append(str(research2))
            
            research_text = ', '.join(research_interests) if research_interests else 'Research and Academia'
            
            # Override email with your Gmail for testing
            test_email = "abhavsingh001@gmail.com"
            
            print(f"\n👨‍🏫 First Professor Found:")
            print(f"   Name: {name}")
            print(f"   Original Email: {email}")
            print(f"   🔄 Test Email (overridden): {test_email}")
            print(f"   Research: {research_text}")
            print()
            
            response = input("Send test email to your Gmail? (yes/no): ").strip().lower()
            if response == 'yes':
                send_email(str(name), test_email, research_text)
            else:
                print("Aborted.")
            
            break
    else:
        print("❌ No valid professor found in Excel file")

if __name__ == "__main__":
    main()
