"""Triage Pydantic schemas for API validation and serialization."""

from datetime import datetime
from typing import Optional, List, Dict, Any

from pydantic import BaseModel, Field

from app.models.triage import UrgencyLevel, TriageStatus


# Location schemas
class LocationCoordinates(BaseModel):
    """Geographic coordinates schema."""
    lat: float = Field(..., ge=-90, le=90, description="Latitude")
    lng: float = Field(..., ge=-180, le=180, description="Longitude")
    address: Optional[str] = None


# Symptom schemas
class SymptomInput(BaseModel):
    """Individual symptom input schema."""
    name: str = Field(..., min_length=1, description="Symptom name")
    severity: int = Field(..., ge=1, le=10, description="Severity on scale 1-10")
    duration: Optional[str] = None
    description: Optional[str] = None


class MedicalHistoryItem(BaseModel):
    """Medical history item schema."""
    condition: str
    diagnosed_date: Optional[str] = None
    status: str = "active"  # active, resolved, chronic


class MedicationItem(BaseModel):
    """Medication item schema."""
    name: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    start_date: Optional[str] = None


class AllergyItem(BaseModel):
    """Allergy item schema."""
    allergen: str
    reaction: Optional[str] = None
    severity: Optional[str] = "mild"  # mild, moderate, severe


# Triage request schemas
class TriageSessionCreate(BaseModel):
    """Triage session creation schema."""
    chief_complaint: str = Field(..., min_length=5, description="Main complaint or reason for visit")
    symptoms: Optional[List[SymptomInput]] = []
    duration: Optional[str] = None
    
    # Patient demographics
    patient_age: Optional[int] = Field(None, ge=0, le=120)
    patient_gender: Optional[str] = Field(None, regex="^(male|female|other|prefer_not_to_say)$")
    
    # Medical history
    medical_history: Optional[List[MedicalHistoryItem]] = []
    current_medications: Optional[List[MedicationItem]] = []
    allergies: Optional[List[AllergyItem]] = []
    
    # Location for service recommendations
    patient_location: Optional[LocationCoordinates] = None


class TriageSessionUpdate(BaseModel):
    """Triage session update schema."""
    symptoms: Optional[List[SymptomInput]] = None
    duration: Optional[str] = None
    medical_history: Optional[List[MedicalHistoryItem]] = None
    current_medications: Optional[List[MedicationItem]] = None
    allergies: Optional[List[AllergyItem]] = None
    patient_location: Optional[LocationCoordinates] = None


# AI Assessment schemas
class AIAssessment(BaseModel):
    """AI assessment result schema."""
    analysis: str
    confidence_score: float = Field(..., ge=0, le=1)
    suggested_conditions: List[str] = []
    red_flags: List[str] = []
    recommendations: List[str] = []


# Response schemas
class TriageSessionInDB(BaseModel):
    """Triage session database schema."""
    id: int
    user_id: int
    session_id: str
    status: TriageStatus
    chief_complaint: str
    symptoms: Optional[Dict[str, Any]] = None
    duration: Optional[str] = None
    
    urgency_level: Optional[UrgencyLevel] = None
    risk_score: Optional[float] = None
    ai_assessment: Optional[Dict[str, Any]] = None
    
    patient_age: Optional[int] = None
    patient_gender: Optional[str] = None
    medical_history: Optional[Dict[str, Any]] = None
    current_medications: Optional[Dict[str, Any]] = None
    allergies: Optional[Dict[str, Any]] = None
    
    recommendation: Optional[str] = None
    recommended_action: Optional[str] = None
    patient_location: Optional[Dict[str, Any]] = None
    
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TriageSession(TriageSessionInDB):
    """Triage session API response schema."""
    pass


class TriageAssessmentResponse(BaseModel):
    """Triage assessment response schema."""
    session_id: str
    urgency_level: UrgencyLevel
    risk_score: float = Field(..., ge=0, le=100)
    recommendation: str
    recommended_action: str
    ai_assessment: Optional[AIAssessment] = None
    next_steps: List[str] = []
    estimated_wait_time: Optional[str] = None


class TriageListResponse(BaseModel):
    """Triage session list response schema."""
    sessions: List[TriageSession]
    total: int
    page: int
    page_size: int
    has_next: bool


# Speech input schema
class SpeechTriageInput(BaseModel):
    """Speech-to-text triage input schema."""
    audio_data: str = Field(..., description="Base64 encoded audio data")
    audio_format: str = Field(default="wav", description="Audio format (wav, mp3, etc.)")
    language: str = Field(default="en-US", description="Language code")
    patient_age: Optional[int] = Field(None, ge=0, le=120)
    patient_gender: Optional[str] = Field(None, regex="^(male|female|other|prefer_not_to_say)$")
    patient_location: Optional[LocationCoordinates] = None