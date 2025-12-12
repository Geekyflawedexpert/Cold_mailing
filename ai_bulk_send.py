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
import google.generativeai as genai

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

# Resume path
RESUME_PATH = "/Users/abhav/Cold_mailing/resume.pdf"

# Email limits
MAX_EMAILS_PER_DAY = 300


def generate_personalized_email_with_ai(prof_name, research_interests):
    """Use Gemini AI to generate a personalized email"""
    
    try:
        # Configure Gemini
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-1.5-flash')  # Updated model name
        
        # Create prompt for Gemini
        prompt = f"""
You are helping a student write a professional cold email to a Data Science/AI professor for research collaboration.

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

CRITICAL REQUIREMENTS:
1. **Technical & Professional**: Write for a DS/AI professor. Use technical terminology appropriately. Mention specific ML/AI methods, frameworks, or techniques relevant to their research.
2. **Economics + Tech Intersection**: Highlight how Economics background provides unique perspective for DS/AI research (econometrics, causal inference, time-series analysis, behavioral data, optimization, game theory applications in AI).
3. **Demonstrate Technical Competence**: Reference relevant technical skills - Python, R, statistical modeling, machine learning, data analysis. Connect these to their specific research in {research_interests}.
4. **Show Research Understanding**: Mention specific ML/AI techniques related to their work (e.g., deep learning, NLP, computer vision, reinforcement learning, causal ML, etc. as applicable).
5. **Be Specific, Not Generic**: Lead with technical curiosity about their research. Avoid fluffy language. Be direct and precise.
6. **Quantitative Mindset**: Emphasize analytical thinking, statistical rigor, and computational skills from Economics training.
7. **Concise & Clear**: 200-250 words max. Technical but accessible.
8. **Include Portfolio**: Mention that they can view more of the student's work at {SENDER_WEBSITE} (naturally integrated, not forced).
9. **Format**: HTML with <p> tags, NO subject line, end with professional signature including portfolio link.

TONE GUIDANCE:
- Technical but not pretentious
- Show you understand their research domain
- Enthusiastic about intersection of Economics/Statistics and AI/ML
- Highlight quantitative and computational skills
- Mention any relevant projects, coursework, or technical experience (reference portfolio: https://geekyflawedexpert.github.io)
- Be confident in your technical foundation
- Include portfolio link in signature or body to showcase relevant projects

Generate the email body in HTML format:
"""
        
        print(f"  🤖 Generating personalized email with AI...")
        response = model.generate_content(prompt)
        email_html = response.text
        
        # Clean up if the AI adds markdown code blocks
        email_html = email_html.replace("```html", "").replace("```", "").strip()
        
        # Add signature if not included by AI
        if SENDER_NAME not in email_html[-200:]:  # Check last 200 chars for signature
            signature = f"""
            <p>Best regards,<br>
            <strong>{SENDER_NAME}</strong><br>
            {SENDER_DEPARTMENT}<br>
            IIT Bombay<br>
            Roll No: {SENDER_ROLL_NO}<br>
            Portfolio: <a href="{SENDER_WEBSITE}">{SENDER_WEBSITE}</a><br>
            Email: {SSO_EMAIL}</p>
            """
            email_html += signature
        
        return f"<html><body>{email_html}</body></html>"
        
    except Exception as e:
        print(f"  ⚠️  AI generation failed: {str(e)}")
        print(f"  📝 Using fallback template...")
        return create_fallback_template(prof_name, research_interests)


def create_fallback_template(prof_name, research_interests):
    """Fallback template if AI fails"""
    
    return f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6;">
            <p>Dear Prof. {prof_name},</p>
            
            <p>I've been following your work in <strong>{research_interests}</strong>, and I'm particularly 
            interested in how these methods intersect with econometric modeling and causal inference—areas 
            where my Economics training has given me a solid quantitative foundation.</p>
            
            <p>As an Economics student at IIT Bombay, I've developed strong skills in statistical analysis, 
            Python/R programming, and mathematical optimization. I'm especially drawn to applying machine 
            learning techniques to economic data and behavioral analysis. Your research in 
            <strong>{research_interests}</strong> aligns well with my interest in leveraging computational 
            methods for data-driven insights.</p>
            
            <p>I've worked with regression models, time-series forecasting, and panel data analysis, and I'm 
            eager to expand into more advanced ML/AI applications. I believe my background in economic theory 
            combined with technical skills could bring a unique perspective to your research group.</p>
            
            <p>I've attached my resume with details on my projects and coursework. Would you have time for 
            a brief discussion about potential research opportunities? I'm happy to adapt to your schedule.</p>
            
            <p>Thank you for your consideration.</p>
            
            <p>Best regards,<br>
            <strong>{SENDER_NAME}</strong><br>
            {SENDER_DEPARTMENT}, IIT Bombay<br>
            Roll No: {SENDER_ROLL_NO}<br>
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
        return True
        
    except Exception as e:
        print(f"  ❌ Failed: {str(e)}")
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
    professors = load_professors_from_excel(excel_file)
    
    if not professors:
        print("❌ No valid professors found in Excel file!")
        print("Make sure the file has 'people-entry' (name) and 'people-entry 3' (email) columns.")
        return
    
    # HARD FAILSAFE: Enforce 300 email limit
    if len(professors) > MAX_EMAILS_PER_DAY:
        print(f"🚨 FAILSAFE TRIGGERED: {len(professors)} professors found, but HARD LIMIT is {MAX_EMAILS_PER_DAY} emails/day")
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
