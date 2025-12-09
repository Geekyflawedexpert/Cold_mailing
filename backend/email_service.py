import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from config import SSO_EMAIL, SSO_PASSWORD, SMTP_SERVER, SMTP_PORT, SMTP_USE_TLS


class EmailService:
    def __init__(self):
        self.smtp_server = SMTP_SERVER
        self.smtp_port = SMTP_PORT
        self.use_tls = SMTP_USE_TLS
        self.sender_email = SSO_EMAIL
        self.sender_password = SSO_PASSWORD
        
        # Validate credentials
        if not self.sender_email or not self.sender_password:
            raise ValueError(
                "SSO_EMAIL and SSO_PASSWORD must be set in .env file. "
                "Please configure your IITB credentials."
            )
    
    def send_email(
        self, 
        recipient: str, 
        subject: str, 
        body: str,
        html: bool = True
    ) -> dict:
        """Send email via SMTP"""
        try:
            # Create message
            message = MIMEMultipart("alternative")
            message["From"] = self.sender_email
            message["To"] = recipient
            message["Subject"] = subject
            
            # Attach body
            if html:
                part = MIMEText(body, "html")
            else:
                part = MIMEText(body, "plain")
            message.attach(part)
            
            # Connect to SMTP server and send
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()  # Secure connection
                
                # Login with SSO credentials
                server.login(self.sender_email, self.sender_password)
                
                # Send email
                server.send_message(message)
            
            return {
                "success": True,
                "recipient": recipient,
                "subject": subject
            }
        
        except smtplib.SMTPAuthenticationError:
            return {
                "success": False,
                "error": "SMTP Authentication failed. Check your SSO credentials in .env file.",
                "recipient": recipient
            }
        except smtplib.SMTPException as e:
            return {
                "success": False,
                "error": f"SMTP error: {str(e)}",
                "recipient": recipient
            }
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to send email: {str(e)}",
                "recipient": recipient
            }
    
    def get_user_email(self) -> str:
        """Get the authenticated user's email address"""
        return self.sender_email
    
    def test_connection(self) -> dict:
        """Test SMTP connection and authentication"""
        try:
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                if self.use_tls:
                    server.starttls()
                server.login(self.sender_email, self.sender_password)
            
            return {
                "success": True,
                "message": f"Successfully connected to {self.smtp_server}",
                "email": self.sender_email
            }
        except smtplib.SMTPAuthenticationError:
            return {
                "success": False,
                "error": "Authentication failed. Check your SSO credentials."
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }


# Global instance
email_service = None


def get_email_service():
    """Get or create Email service instance"""
    global email_service
    if email_service is None:
        email_service = EmailService()
    return email_service
