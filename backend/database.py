from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from config import DATABASE_URL

# Create engine and session
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Models
class Professor(Base):
    __tablename__ = "professors"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    department = Column(String)
    research_interests = Column(Text)  # Comma-separated or JSON
    university = Column(String, default="IIT Bombay")
    created_at = Column(DateTime, default=datetime.utcnow)


class EmailCampaign(Base):
    __tablename__ = "email_campaigns"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    template = Column(Text)  # Email template with {variables}
    created_at = Column(DateTime, default=datetime.utcnow)
    sent_count = Column(Integer, default=0)


class SentEmail(Base):
    __tablename__ = "sent_emails"
    
    id = Column(Integer, primary_key=True, index=True)
    professor_id = Column(Integer)
    campaign_id = Column(Integer)
    recipient_email = Column(String)
    subject = Column(String)
    body = Column(Text)
    status = Column(String, default="sent")  # sent, opened, replied, bounced
    sent_at = Column(DateTime, default=datetime.utcnow)
    replied_at = Column(DateTime, nullable=True)
    reply_preview = Column(Text, nullable=True)


# Create tables
Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
