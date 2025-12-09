from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from typing import List
from datetime import timedelta

from config import APP_NAME, DEBUG, JWT_ACCESS_TOKEN_EXPIRE_MINUTES
from database import get_db, Professor as ProfessorModel, EmailCampaign as EmailCampaignModel, SentEmail as SentEmailModel
from schemas import Professor, ProfessorCreate, EmailCampaign, EmailCampaignCreate, SendEmailRequest, BulkSendRequest, SentEmail
from email_service import get_email_service
from ldap_auth import get_ldap_auth_service
from auth_utils import create_access_token, get_current_user
from auth_schemas import LoginRequest, Token, UserResponse

# Initialize FastAPI app
app = FastAPI(title=APP_NAME, debug=DEBUG)

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============= HEALTH CHECK =============
@app.get("/")
def health_check():
    return {
        "status": "healthy",
        "message": "Cold Mailing App Backend is running",
        "version": "1.0.0"
    }


# ============= AUTHENTICATION ENDPOINTS =============
@app.post("/api/auth/login", response_model=Token)
def login(login_data: LoginRequest):
    """Login with IITB SSO credentials"""
    ldap_service = get_ldap_auth_service()
    
    # Authenticate against LDAP
    auth_result = ldap_service.authenticate(login_data.username, login_data.password)
    
    if not auth_result["success"]:
        raise HTTPException(
            status_code=401,
            detail=auth_result.get("message", "Authentication failed")
        )
    
    # Create JWT token
    access_token_expires = timedelta(minutes=JWT_ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={
            "sub": auth_result["username"],
            "email": auth_result["email"],
            "full_name": auth_result.get("full_name", auth_result["username"])
        },
        expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }


@app.get("/api/auth/me", response_model=UserResponse)
async def get_current_user_info(current_user: dict = Depends(get_current_user)):
    """Get current authenticated user info"""
    return current_user


@app.get("/api/status")
def get_status():
    try:
        email_service = get_email_service()
        result = email_service.test_connection()
        if result["success"]:
            return {
                "status": "connected",
                "authenticated_email": result["email"],
                "smtp_server": email_service.smtp_server
            }
        else:
            return {
                "status": "error",
                "message": result["error"]
            }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


# ============= PROFESSOR ENDPOINTS =============
@app.post("/api/professors/", response_model=Professor)
def create_professor(professor: ProfessorCreate, db: Session = Depends(get_db)):
    """Add a new professor"""
    db_professor = ProfessorModel(**professor.dict())
    db.add(db_professor)
    db.commit()
    db.refresh(db_professor)
    return db_professor


@app.get("/api/professors/", response_model=List[Professor])
def get_professors(db: Session = Depends(get_db)):
    """Get all professors"""
    professors = db.query(ProfessorModel).all()
    return professors


@app.get("/api/professors/{professor_id}", response_model=Professor)
def get_professor(professor_id: int, db: Session = Depends(get_db)):
    """Get a specific professor"""
    professor = db.query(ProfessorModel).filter(ProfessorModel.id == professor_id).first()
    if not professor:
        raise HTTPException(status_code=404, detail="Professor not found")
    return professor


@app.post("/api/professors/bulk-upload")
def bulk_upload_professors(professors: List[ProfessorCreate], db: Session = Depends(get_db)):
    """Upload multiple professors at once"""
    added_professors = []
    errors = []
    
    for prof_data in professors:
        try:
            # Check if email already exists
            existing = db.query(ProfessorModel).filter(ProfessorModel.email == prof_data.email).first()
            if existing:
                errors.append(f"Email {prof_data.email} already exists")
                continue
            
            db_professor = ProfessorModel(**prof_data.dict())
            db.add(db_professor)
            added_professors.append(prof_data.email)
        except Exception as e:
            errors.append(f"Error adding {prof_data.email}: {str(e)}")
    
    db.commit()
    
    return {
        "total": len(professors),
        "added": len(added_professors),
        "failed": len(errors),
        "added_emails": added_professors,
        "errors": errors
    }


@app.delete("/api/professors/{professor_id}")
def delete_professor(professor_id: int, db: Session = Depends(get_db)):
    """Delete a professor"""
    professor = db.query(ProfessorModel).filter(ProfessorModel.id == professor_id).first()
    if not professor:
        raise HTTPException(status_code=404, detail="Professor not found")
    
    db.delete(professor)
    db.commit()
    
    return {"message": "Professor deleted successfully"}


# ============= EMAIL CAMPAIGN ENDPOINTS =============
@app.post("/api/campaigns/", response_model=EmailCampaign)
def create_campaign(campaign: EmailCampaignCreate, db: Session = Depends(get_db)):
    """Create a new email campaign"""
    db_campaign = EmailCampaignModel(**campaign.dict())
    db.add(db_campaign)
    db.commit()
    db.refresh(db_campaign)
    return db_campaign


@app.get("/api/campaigns/", response_model=List[EmailCampaign])
def get_campaigns(db: Session = Depends(get_db)):
    """Get all campaigns"""
    campaigns = db.query(EmailCampaignModel).all()
    return campaigns


@app.get("/api/campaigns/{campaign_id}", response_model=EmailCampaign)
def get_campaign(campaign_id: int, db: Session = Depends(get_db)):
    """Get a specific campaign"""
    campaign = db.query(EmailCampaignModel).filter(EmailCampaignModel.id == campaign_id).first()
    if not campaign:
        raise HTTPException(status_code=404, detail="Campaign not found")
    return campaign


# ============= EMAIL SENDING ENDPOINTS =============
@app.post("/api/emails/send")
def send_email(request: SendEmailRequest, db: Session = Depends(get_db)):
    """Send a single email to a professor"""
    try:
        # Get professor
        professor = db.query(ProfessorModel).filter(ProfessorModel.id == request.professor_id).first()
        if not professor:
            raise HTTPException(status_code=404, detail="Professor not found")
        
        # Send email via SMTP
        email_service = get_email_service()
        result = email_service.send_email(
            recipient=professor.email,
            subject=request.subject,
            body=request.body
        )
        
        if result["success"]:
            # Record in database
            sent_email = SentEmailModel(
                professor_id=request.professor_id,
                campaign_id=request.campaign_id,
                recipient_email=professor.email,
                subject=request.subject,
                body=request.body,
                status="sent"
            )
            db.add(sent_email)
            
            # Update campaign sent count
            if request.campaign_id:
                campaign = db.query(EmailCampaignModel).filter(EmailCampaignModel.id == request.campaign_id).first()
                if campaign:
                    campaign.sent_count += 1
            
            db.commit()
            db.refresh(sent_email)
            
            return {
                "success": True,
                "message": f"Email sent to {professor.email}",
                "sent_email_id": sent_email.id
            }
        else:
            return {
                "success": False,
                "error": result.get("error"),
                "recipient": professor.email
            }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/emails/bulk-send")
def bulk_send_emails(request: BulkSendRequest, db: Session = Depends(get_db)):
    """Send emails to multiple professors using a template"""
    try:
        email_service = get_email_service()
        results = {
            "total": len(request.professor_ids),
            "sent": 0,
            "failed": 0,
            "details": []
        }
        
        for prof_id in request.professor_ids:
            professor = db.query(ProfessorModel).filter(ProfessorModel.id == prof_id).first()
            if not professor:
                results["details"].append({
                    "professor_id": prof_id,
                    "status": "failed",
                    "reason": "Professor not found"
                })
                results["failed"] += 1
                continue
            
            # Personalize template
            personalized_body = request.template.format(
                professor_name=professor.name,
                research_interests=professor.research_interests,
                department=professor.department
            )
            
            # Send email
            send_result = email_service.send_email(
                recipient=professor.email,
                subject="Collaboration Opportunity - Research Project",
                body=personalized_body
            )
            
            if send_result["success"]:
                # Record in database
                sent_email = SentEmailModel(
                    professor_id=prof_id,
                    campaign_id=request.campaign_id,
                    recipient_email=professor.email,
                    subject="Collaboration Opportunity - Research Project",
                    body=personalized_body,
                    status="sent"
                )
                db.add(sent_email)
                results["sent"] += 1
                results["details"].append({
                    "professor_id": prof_id,
                    "professor_name": professor.name,
                    "status": "sent",
                    "email": professor.email
                })
            else:
                results["failed"] += 1
                results["details"].append({
                    "professor_id": prof_id,
                    "professor_name": professor.name,
                    "status": "failed",
                    "reason": send_result.get("error")
                })
        
        # Update campaign sent count
        campaign = db.query(EmailCampaignModel).filter(EmailCampaignModel.id == request.campaign_id).first()
        if campaign:
            campaign.sent_count += results["sent"]
        
        db.commit()
        
        return results
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# ============= EMAIL TRACKING ENDPOINTS =============
@app.get("/api/emails/sent", response_model=List[SentEmail])
def get_sent_emails(db: Session = Depends(get_db)):
    """Get all sent emails"""
    sent_emails = db.query(SentEmailModel).all()
    return sent_emails


@app.get("/api/emails/campaign/{campaign_id}", response_model=List[SentEmail])
def get_campaign_emails(campaign_id: int, db: Session = Depends(get_db)):
    """Get all emails sent in a campaign"""
    emails = db.query(SentEmailModel).filter(SentEmailModel.campaign_id == campaign_id).all()
    return emails


@app.get("/api/emails/statistics")
def get_email_statistics(db: Session = Depends(get_db)):
    """Get email statistics"""
    total_sent = db.query(SentEmailModel).count()
    replied = db.query(SentEmailModel).filter(SentEmailModel.status == "replied").count()
    bounced = db.query(SentEmailModel).filter(SentEmailModel.status == "bounced").count()
    
    return {
        "total_sent": total_sent,
        "replied": replied,
        "bounced": bounced,
        "reply_rate": f"{(replied / total_sent * 100):.2f}%" if total_sent > 0 else "0%"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
