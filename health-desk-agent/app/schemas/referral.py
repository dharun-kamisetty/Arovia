"""Referral Pydantic schemas for API validation and serialization."""

from datetime import datetime
from typing import Optional, List, Dict, Any

from pydantic import BaseModel, Field

from app.models.referral import ReferralType, ReferralStatus


# Provider schemas
class ProviderContact(BaseModel):
    """Provider contact information schema."""
    phone: Optional[str] = None
    email: Optional[str] = None
    address: Optional[str] = None
    website: Optional[str] = None


class ProviderInfo(BaseModel):
    """Healthcare provider information schema."""
    name: str
    specialty: Optional[str] = None
    contact: Optional[ProviderContact] = None
    rating: Optional[float] = Field(None, ge=0, le=5)
    distance: Optional[float] = None  # in kilometers
    accepts_insurance: Optional[bool] = None


# Referral request schemas
class ReferralCreate(BaseModel):
    """Referral creation schema."""
    triage_session_id: Optional[int] = None
    referral_type: ReferralType
    reason_for_referral: str = Field(..., min_length=10)
    clinical_summary: Optional[str] = None
    urgency_level: str = Field(default="routine", regex="^(routine|urgent|stat)$")
    
    # Provider selection
    provider_name: Optional[str] = None
    provider_specialty: Optional[str] = None
    provider_contact: Optional[ProviderContact] = None
    
    # Clinical information
    chief_complaint: Optional[str] = None
    diagnosis_impression: Optional[str] = None
    recommendations: Optional[str] = None
    follow_up_instructions: Optional[str] = None
    
    # Administrative
    insurance_info: Optional[Dict[str, Any]] = None
    prior_authorization_required: bool = False
    
    # Scheduling
    requested_appointment_date: Optional[datetime] = None
    
    # Notes
    referral_notes: Optional[str] = None
    patient_instructions: Optional[str] = None


class ReferralUpdate(BaseModel):
    """Referral update schema."""
    status: Optional[ReferralStatus] = None
    provider_name: Optional[str] = None
    provider_specialty: Optional[str] = None
    provider_contact: Optional[ProviderContact] = None
    clinical_summary: Optional[str] = None
    recommendations: Optional[str] = None
    follow_up_instructions: Optional[str] = None
    scheduled_appointment_date: Optional[datetime] = None
    referral_notes: Optional[str] = None
    patient_instructions: Optional[str] = None


# Response schemas
class ReferralInDB(BaseModel):
    """Referral database schema."""
    id: int
    user_id: int
    triage_session_id: Optional[int] = None
    referral_number: str
    referral_type: ReferralType
    status: ReferralStatus
    
    provider_name: Optional[str] = None
    provider_specialty: Optional[str] = None
    provider_contact: Optional[Dict[str, Any]] = None
    
    reason_for_referral: str
    clinical_summary: Optional[str] = None
    urgency_level: Optional[str] = None
    
    patient_demographics: Optional[Dict[str, Any]] = None
    chief_complaint: Optional[str] = None
    relevant_symptoms: Optional[Dict[str, Any]] = None
    medical_history: Optional[Dict[str, Any]] = None
    current_medications: Optional[Dict[str, Any]] = None
    allergies: Optional[Dict[str, Any]] = None
    
    diagnosis_impression: Optional[str] = None
    recommendations: Optional[str] = None
    follow_up_instructions: Optional[str] = None
    
    insurance_info: Optional[Dict[str, Any]] = None
    prior_authorization_required: bool
    estimated_cost: Optional[str] = None
    
    referral_notes: Optional[str] = None
    patient_instructions: Optional[str] = None
    
    requested_appointment_date: Optional[datetime] = None
    scheduled_appointment_date: Optional[datetime] = None
    
    created_at: datetime
    updated_at: datetime
    sent_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class Referral(ReferralInDB):
    """Referral API response schema."""
    pass


class ReferralListResponse(BaseModel):
    """Referral list response schema."""
    referrals: List[Referral]
    total: int
    page: int
    page_size: int
    has_next: bool


# Service finder schemas
class ServiceLocation(BaseModel):
    """Healthcare service location schema."""
    name: str
    type: str  # "hospital", "clinic", "pharmacy", "diagnostic"
    address: str
    coordinates: Dict[str, float]  # {"lat": float, "lng": float}
    distance: float  # in kilometers
    rating: Optional[float] = Field(None, ge=0, le=5)
    phone: Optional[str] = None
    website: Optional[str] = None
    hours: Optional[Dict[str, Any]] = None
    services: Optional[List[str]] = []
    accepts_insurance: Optional[bool] = None
    wait_time: Optional[str] = None


class ServiceSearchRequest(BaseModel):
    """Service search request schema."""
    location: Dict[str, float] = Field(..., description="User location coordinates")
    service_type: str = Field(..., regex="^(hospital|clinic|pharmacy|diagnostic|all)$")
    specialty: Optional[str] = None
    radius: int = Field(default=10, ge=1, le=50, description="Search radius in kilometers")
    limit: int = Field(default=10, ge=1, le=50, description="Maximum number of results")
    insurance_required: Optional[bool] = None
    open_now: Optional[bool] = None


class ServiceSearchResponse(BaseModel):
    """Service search response schema."""
    services: List[ServiceLocation]
    total_found: int
    search_location: Dict[str, float]
    search_radius: int
    search_type: str


# AI analysis schemas
class AIAnalysisRequest(BaseModel):
    """AI analysis request schema."""
    text: str = Field(..., min_length=10, description="Text to analyze")
    analysis_type: str = Field(..., regex="^(summarize|translate|risk_score|recommendation)$")
    context: Optional[Dict[str, Any]] = None
    language: Optional[str] = "en"


class AIAnalysisResponse(BaseModel):
    """AI analysis response schema."""
    analysis_type: str
    input_text: str
    result: str
    confidence_score: Optional[float] = Field(None, ge=0, le=1)
    metadata: Optional[Dict[str, Any]] = None
    processing_time: float