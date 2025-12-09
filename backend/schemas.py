from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class ProfessorBase(BaseModel):
    name: str
    email: EmailStr
    department: str
    research_interests: str


class ProfessorCreate(ProfessorBase):
    pass


class Professor(ProfessorBase):
    id: int
    university: str
    created_at: datetime

    class Config:
        from_attributes = True


class EmailCampaignBase(BaseModel):
    name: str
    template: str


class EmailCampaignCreate(EmailCampaignBase):
    pass


class EmailCampaign(EmailCampaignBase):
    id: int
    created_at: datetime
    sent_count: int

    class Config:
        from_attributes = True


class SentEmailBase(BaseModel):
    professor_id: int
    campaign_id: int
    recipient_email: str
    subject: str
    body: str


class SentEmailCreate(SentEmailBase):
    pass


class SentEmail(SentEmailBase):
    id: int
    status: str
    sent_at: datetime
    replied_at: Optional[datetime] = None
    reply_preview: Optional[str] = None

    class Config:
        from_attributes = True


class SendEmailRequest(BaseModel):
    professor_id: int
    subject: str
    body: str
    campaign_id: Optional[int] = None


class BulkSendRequest(BaseModel):
    campaign_id: int
    template: str
    professor_ids: list[int]
