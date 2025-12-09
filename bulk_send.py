#!/usr/bin/env python3
"""
Bulk Cold Email Sender for Professors
Sends personalized emails with resume attachment from a CSV database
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

# Resume path - modify this!
RESUME_PATH = "/Users/abhav/Cold_mailing/resume.pdf"  # UPDATE THIS PATH


def create_email_template(prof_name, research_interests):
    """Create personalized email body"""
    
    template = f"""
    <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6;">
            <p>Dear Prof. {prof_name},</p>
            
            <p>I hope this email finds you well.</p>
            
            <p>I am {SENDER_NAME}, a {SENDER_DEPARTMENT} student at IIT Bombay (Roll No: {SENDER_ROLL_NO}). 
            I have been following your research work, particularly in <strong>{research_interests}</strong>, 
            and I am deeply interested in the innovative approaches you have taken.</p>
            
            <p>I am writing to express my keen interest in exploring potential research opportunities 
            under your guidance. Your work aligns perfectly with my academic interests and career aspirations. 
            I would be honored to contribute to your ongoing projects or assist in any research initiatives 
            you might have.</p>
            
            <p>I have attached my resume for your reference. I would greatly appreciate the opportunity 
            to discuss how I might contribute to your research group.</p>
            
            <p>Thank you for considering my request. I look forward to hearing from you.</p>
            
            <p>Best regards,<br>
            <strong>{SENDER_NAME}</strong><br>
            {SENDER_DEPARTMENT}<br>
            IIT Bombay<br>
            Roll No: {SENDER_ROLL_NO}<br>
            Email: {SSO_EMAIL}</p>
        </body>
    </html>
    """
    
    return template


def send_email_with_resume(prof_name, prof_email, research_interests):
    """Send personalized email with resume attachment"""
    
    try:
        # Create message
        msg = MIMEMultipart("alternative")
        msg["From"] = f"{SENDER_NAME} <{SSO_EMAIL}>"
        msg["To"] = prof_email
        msg["Subject"] = f"Research Opportunity Inquiry - {SENDER_NAME}, IIT Bombay"
        
        # Create personalized email body
        body = create_email_template(prof_name, research_interests)
        html_part = MIMEText(body, "html")
        msg.attach(html_part)
        
        # Attach resume if it exists
        if os.path.exists(RESUME_PATH):
            with open(RESUME_PATH, "rb") as attachment:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(attachment.read())
                encoders.encode_base64(part)
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename={SENDER_NAME}_Resume.pdf"
                )
                msg.attach(part)
            print(f"  📎 Resume attached: {RESUME_PATH}")
        else:
            print(f"  ⚠️  Warning: Resume not found at {RESUME_PATH}")
        
        # Connect and send
        print(f"  🔗 Connecting to {SMTP_SERVER}...")
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            
            # Authenticate (use SSO token with email - we know this works!)
            if SSO_TOKEN:
                server.login(SSO_EMAIL, SSO_TOKEN)
            else:
                server.login(SSO_EMAIL, SSO_PASSWORD)
            
            # Send email
            server.send_message(msg)
        
        print(f"  ✅ Email sent successfully to {prof_email}!")
        return True
        
    except Exception as e:
        print(f"  ❌ Failed to send email: {str(e)}")
        return False


def load_professors_from_csv(csv_file):
    """Load professor data from CSV file"""
    professors = []
    
    try:
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                professors.append({
                    'name': row.get('name', ''),
                    'email': row.get('email', ''),
                    'research_interests': row.get('research_interests', '')
                })
        print(f"✅ Loaded {len(professors)} professors from {csv_file}")
        return professors
    except FileNotFoundError:
        print(f"❌ CSV file not found: {csv_file}")
        return []
    except Exception as e:
        print(f"❌ Error reading CSV: {str(e)}")
        return []


def main():
    print("=" * 70)
    print("Cold Mailing Script - Personalized Email Sender")
    print("=" * 70)
    print()
    
    # Check credentials
    if not SSO_EMAIL or (not SSO_TOKEN and not SSO_PASSWORD):
        print("❌ Error: Email credentials not configured in .env file")
        return
    
    # Check resume
    if not os.path.exists(RESUME_PATH):
        print(f"⚠️  Warning: Resume not found at {RESUME_PATH}")
        print("Please update RESUME_PATH in the script or place resume.pdf in the project folder")
        print()
    
    # CSV file path
    csv_file = Path(__file__).parent / "professors.csv"
    
    if not os.path.exists(csv_file):
        print(f"❌ CSV file not found: {csv_file}")
        print()
        print("Creating sample professors.csv file...")
        create_sample_csv(csv_file)
        print(f"✅ Sample CSV created at {csv_file}")
        print("Please edit this file with actual professor data and run again!")
        return
    
    # Load professors
    professors = load_professors_from_csv(csv_file)
    
    if not professors:
        print("No professors found in CSV file!")
        return
    
    print()
    print(f"📧 Ready to send {len(professors)} emails")
    print(f"From: {SSO_EMAIL}")
    print(f"Resume: {RESUME_PATH if os.path.exists(RESUME_PATH) else 'NOT ATTACHED'}")
    print()
    
    # Confirm before sending
    response = input("Do you want to proceed? (yes/no): ").strip().lower()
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
        print(f"\n[{i}/{len(professors)}] {prof['name']} ({prof['email']})")
        
        success = send_email_with_resume(
            prof['name'],
            prof['email'],
            prof['research_interests']
        )
        
        if success:
            sent_count += 1
        else:
            failed_count += 1
        
        # Wait between emails to avoid rate limiting
        if i < len(professors):
            print("  ⏳ Waiting 2 seconds before next email...")
            time.sleep(2)
    
    # Summary
    print()
    print("=" * 70)
    print("Summary:")
    print(f"✅ Sent: {sent_count}")
    print(f"❌ Failed: {failed_count}")
    print(f"📊 Total: {len(professors)}")
    print("=" * 70)


def create_sample_csv(csv_file):
    """Create a sample CSV file for professors"""
    sample_data = [
        {
            'name': 'Dr. Sample Professor',
            'email': 'sample@example.com',
            'research_interests': 'Machine Learning, Artificial Intelligence'
        },
        {
            'name': 'Dr. Another Professor',
            'email': 'another@example.com',
            'research_interests': 'Data Science, Neural Networks'
        }
    ]
    
    with open(csv_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ['name', 'email', 'research_interests']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(sample_data)


if __name__ == "__main__":
    main()
