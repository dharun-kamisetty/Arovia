"""Referral model for healthcare provider referrals."""

from enum import Enum
from typing import Dict, Any

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum as SQLEnum, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database import Base


class ReferralType(str, Enum):
    """Referral type enumeration."""
    EMERGENCY = "emergency"
    URGENT_CARE = "urgent_care"
    PRIMARY_CARE = "primary_care"
    SPECIALIST = "specialist"
    DIAGNOSTIC = "diagnostic"
    PHARMACY = "pharmacy"


class ReferralStatus(str, Enum):
    """Referral status enumeration."""
    PENDING = "pending"
    SENT = "sent"
    ACKNOWLEDGED = "acknowledged"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class Referral(Base):
    """Referral model for healthcare provider referrals."""

    __tablename__ = "referrals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    triage_session_id = Column(Integer, ForeignKey("triage_sessions.id"), nullable=True, index=True)
    
    # Referral details
    referral_number = Column(String, unique=True, nullable=False, index=True)
    referral_type = Column(SQLEnum(ReferralType), nullable=False)
    status = Column(SQLEnum(ReferralStatus), default=ReferralStatus.PENDING, nullable=False)
    
    # Provider information
    provider_name = Column(String, nullable=True)
    provider_specialty = Column(String, nullable=True)
    provider_contact = Column(JSON, nullable=True)  # {"phone": str, "email": str, "address": str}
    
    # Referral content
    reason_for_referral = Column(Text, nullable=False)
    clinical_summary = Column(Text, nullable=True)
    urgency_level = Column(String, nullable=True)  # "routine", "urgent", "stat"
    
    # Patient information snapshot
    patient_demographics = Column(JSON, nullable=True)
    chief_complaint = Column(Text, nullable=True)
    relevant_symptoms = Column(JSON, nullable=True)
    medical_history = Column(JSON, nullable=True)
    current_medications = Column(JSON, nullable=True)
    allergies = Column(JSON, nullable=True)
    
    # Assessment results
    diagnosis_impression = Column(Text, nullable=True)
    recommendations = Column(Text, nullable=True)
    follow_up_instructions = Column(Text, nullable=True)
    
    # Administrative
    insurance_info = Column(JSON, nullable=True)
    prior_authorization_required = Column(Boolean, default=False)
    estimated_cost = Column(String, nullable=True)
    
    # Communication
    referral_notes = Column(Text, nullable=True)  # Internal notes
    patient_instructions = Column(Text, nullable=True)  # Instructions for patient
    
    # Scheduling
    requested_appointment_date = Column(DateTime(timezone=True), nullable=True)
    scheduled_appointment_date = Column(DateTime(timezone=True), nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    user = relationship("User", back_populates="referrals")
    triage_session = relationship("TriageSession", back_populates="referrals")

    def __repr__(self) -> str:
        return f"<Referral(id={self.id}, referral_number='{self.referral_number}', type='{self.referral_type.value}', status='{self.status.value}')>"