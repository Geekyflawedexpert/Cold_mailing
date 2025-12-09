#!/usr/bin/env python3
"""
Simple script to send cold emails to professors
No need to run the backend server - sends emails directly via SMTP
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dotenv import load_dotenv
import os
from pathlib import Path

# Load environment variables from backend/.env
env_path = Path(__file__).parent / "backend" / ".env"
load_dotenv(env_path)

# SMTP Configuration
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp-auth.iitb.ac.in")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SSO_EMAIL = os.getenv("SSO_EMAIL")
SSO_PASSWORD = os.getenv("SSO_PASSWORD")
SSO_TOKEN = os.getenv("SSO_TOKEN")  # SSO token for authentication
SENDER_NAME = os.getenv("SENDER_NAME", "Abhav Singh")
SENDER_ROLL_NO = os.getenv("SENDER_ROLL_NO", "23B3035")


def send_email(recipient_email, recipient_name, subject, body):
    """Send email via SMTP"""
    try:
        # Create message
        message = MIMEMultipart("alternative")
        message["From"] = f"{SENDER_NAME} <{SSO_EMAIL}>"
        message["To"] = recipient_email
        message["Subject"] = subject
        
        # Attach HTML body
        html_part = MIMEText(body, "html")
        message.attach(html_part)
        
        # Connect to SMTP server
        print(f"Connecting to {SMTP_SERVER}:{SMTP_PORT}...")
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            
            # Try different authentication methods
            auth_success = False
            
            # Method 1: SSO token with roll number
            if SSO_TOKEN and not auth_success:
                try:
                    print(f"Trying: SSO token with roll number ({SENDER_ROLL_NO})...")
                    server.login(SENDER_ROLL_NO, SSO_TOKEN)
                    auth_success = True
                except smtplib.SMTPAuthenticationError:
                    print("  ❌ Failed")
            
            # Method 2: SSO token with full email
            if SSO_TOKEN and not auth_success:
                try:
                    print(f"Trying: SSO token with email ({SSO_EMAIL})...")
                    server.login(SSO_EMAIL, SSO_TOKEN)
                    auth_success = True
                except smtplib.SMTPAuthenticationError:
                    print("  ❌ Failed")
            
            # Method 3: Password with full email
            if SSO_PASSWORD and not auth_success:
                try:
                    print(f"Trying: Password with email ({SSO_EMAIL})...")
                    server.login(SSO_EMAIL, SSO_PASSWORD)
                    auth_success = True
                except smtplib.SMTPAuthenticationError:
                    print("  ❌ Failed")
            
            # Method 4: Password with roll number
            if SSO_PASSWORD and not auth_success:
                try:
                    print(f"Trying: Password with roll number ({SENDER_ROLL_NO})...")
                    server.login(SENDER_ROLL_NO, SSO_PASSWORD)
                    auth_success = True
                except smtplib.SMTPAuthenticationError:
                    print("  ❌ Failed")
            
            if not auth_success:
                raise smtplib.SMTPAuthenticationError(535, "All authentication methods failed")
            
            print(f"✅ Authentication successful!")
            print(f"Sending email to {recipient_email}...")
            server.send_message(message)
        
        print(f"✅ Email sent successfully to {recipient_email}!")
        return True
        
    except smtplib.SMTPAuthenticationError as e:
        print(f"❌ Authentication failed: {str(e)}")
        print("\nPossible reasons:")
        print("1. Incorrect password in .env file")
        print("2. Not connected to IITB network/VPN")
        print("3. IITB SMTP requires app-specific password or different auth method")
        print(f"\nTrying to authenticate with: {SSO_EMAIL}")
        return False
    except Exception as e:
        print(f"❌ Failed to send email: {str(e)}")
        return False


def main():
    print("=" * 60)
    print("Cold Mailing Script - Direct Email Sender")
    print("=" * 60)
    print()
    
    # Check if credentials are set
    if not SSO_EMAIL:
        print("❌ Error: SSO_EMAIL not set in .env file")
        return
    
    if not SSO_TOKEN and not SSO_PASSWORD:
        print("❌ Error: Either SSO_TOKEN or SSO_PASSWORD must be set in .env file")
        return
    
    # Test email to yourself
    recipient_email = "abhavsingh001@gmail.com"
    recipient_name = "Abhav Singh"
    
    subject = "Test Email - Cold Mailing App"
    
    body = f"""
    <html>
        <body>
            <p>Dear {recipient_name},</p>
            
            <p>This is a test email from your Cold Mailing App!</p>
            
            <p>If you receive this, your SMTP configuration is working correctly.</p>
            
            <p>You can now use this script to send emails to professors for research opportunities.</p>
            
            <p>Best regards,<br>
            {SENDER_NAME}<br>
            IIT Bombay</p>
        </body>
    </html>
    """
    
    print(f"From: {SSO_EMAIL}")
    print(f"To: {recipient_email}")
    print(f"Subject: {subject}")
    print()
    
    # Send email
    success = send_email(recipient_email, recipient_name, subject, body)
    
    if success:
        print()
        print("=" * 60)
        print("✅ Test email sent successfully!")
        print("Check your inbox at abhavsingh001@gmail.com")
        print("=" * 60)
    else:
        print()
        print("=" * 60)
        print("❌ Failed to send email. Check the error above.")
        print("=" * 60)


if __name__ == "__main__":
    main()
