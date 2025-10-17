"""Triage session model for symptom assessment and risk evaluation."""

from enum import Enum
from typing import Dict, Any

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum as SQLEnum, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class UrgencyLevel(str, Enum):
    """Urgency level enumeration."""
    LOW = "low"
    MODERATE = "moderate"
    HIGH = "high"
    CRITICAL = "critical"


class TriageStatus(str, Enum):
    """Triage session status enumeration."""
    STARTED = "started"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    REFERRED = "referred"


class TriageSession(Base):
    """Triage session model for symptom assessment."""

    __tablename__ = "triage_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # Session details
    session_id = Column(String, unique=True, nullable=False, index=True)
    status = Column(SQLEnum(TriageStatus), default=TriageStatus.STARTED, nullable=False)
    
    # Symptoms and assessment
    chief_complaint = Column(Text, nullable=False)
    symptoms = Column(JSON, nullable=True)  # List of symptoms with severity
    duration = Column(String, nullable=True)  # How long symptoms have been present
    
    # Assessment results
    urgency_level = Column(SQLEnum(UrgencyLevel), nullable=True)
    risk_score = Column(Float, nullable=True)  # 0-100 risk score
    ai_assessment = Column(JSON, nullable=True)  # AI analysis results
    
    # Additional context
    patient_age = Column(Integer, nullable=True)
    patient_gender = Column(String, nullable=True)
    medical_history = Column(JSON, nullable=True)  # Previous conditions, medications
    current_medications = Column(JSON, nullable=True)
    allergies = Column(JSON, nullable=True)
    
    # Recommendation
    recommendation = Column(Text, nullable=True)
    recommended_action = Column(String, nullable=True)  # "emergency", "urgent_care", "primary_care", "self_care"
    
    # Location for service recommendations
    patient_location = Column(JSON, nullable=True)  # {"lat": float, "lng": float, "address": str}
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", back_populates="triage_sessions")
    referrals = relationship("Referral", back_populates="triage_session")

    def __repr__(self) -> str:
        return f"<TriageSession(id={self.id}, user_id={self.user_id}, status='{self.status.value}', urgency='{self.urgency_level.value if self.urgency_level else None}')>"