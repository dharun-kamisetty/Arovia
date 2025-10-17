"""Health records management routes matching Supabase schema."""

import structlog
from typing import List, Optional
from datetime import date, datetime
from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field

from app.services.supabase_service import supabase_service

logger = structlog.get_logger()
router = APIRouter()

# Mock auth for testing
def get_current_user():
    return {
        "id": "test_user_id_123",
        "email": "test@example.com",
        "full_name": "Test User"
    }

# User Profile Models
class UserProfileBase(BaseModel):
    email: str
    full_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    phone_number: Optional[str] = None
    emergency_contact: Optional[str] = None
    insurance_info: Optional[dict] = None

class UserProfileCreate(UserProfileBase):
    pass

class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    date_of_birth: Optional[date] = None
    phone_number: Optional[str] = None
    emergency_contact: Optional[str] = None
    insurance_info: Optional[dict] = None

class UserProfile(UserProfileBase):
    id: str
    created_at: str
    updated_at: str

# Health Records Models
class HealthRecordBase(BaseModel):
    record_type: str = Field(..., description="Type of health record")
    title: str = Field(..., description="Title of the record")
    description: Optional[str] = None
    record_date: date = Field(..., description="Date of the record")
    doctor_name: Optional[str] = None
    clinic_name: Optional[str] = None
    data: Optional[dict] = None

class HealthRecordCreate(HealthRecordBase):
    pass

class HealthRecordUpdate(BaseModel):
    record_type: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    record_date: Optional[date] = None
    doctor_name: Optional[str] = None
    clinic_name: Optional[str] = None
    data: Optional[dict] = None

class HealthRecord(HealthRecordBase):
    id: str
    user_id: str
    created_at: str
    updated_at: str

# Medication Models
class MedicationBase(BaseModel):
    medication_name: str = Field(..., description="Medication name")
    dosage: str = Field(..., description="Dosage information")
    frequency: str = Field(..., description="Frequency of intake")
    start_date: date = Field(..., description="Start date")
    end_date: Optional[date] = None
    prescribed_by: Optional[str] = None
    purpose: Optional[str] = None
    instructions: Optional[str] = None

class MedicationCreate(MedicationBase):
    pass

class MedicationUpdate(BaseModel):
    medication_name: Optional[str] = None
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    prescribed_by: Optional[str] = None
    purpose: Optional[str] = None
    instructions: Optional[str] = None

class Medication(MedicationBase):
    id: str
    user_id: str
    created_at: str
    updated_at: str

# Appointment Models
class AppointmentBase(BaseModel):
    appointment_type: str = Field(..., description="Type of appointment")
    appointment_date: datetime = Field(..., description="Appointment date and time")
    doctor_name: str = Field(..., description="Doctor name")
    clinic_name: str = Field(..., description="Clinic name")
    reason: Optional[str] = None
    status: str = Field(default="scheduled", description="Appointment status")
    notes: Optional[str] = None

class AppointmentCreate(AppointmentBase):
    pass

class AppointmentUpdate(BaseModel):
    appointment_type: Optional[str] = None
    appointment_date: Optional[datetime] = None
    doctor_name: Optional[str] = None
    clinic_name: Optional[str] = None
    reason: Optional[str] = None
    status: Optional[str] = None
    notes: Optional[str] = None

class Appointment(AppointmentBase):
    id: str
    user_id: str
    created_at: str
    updated_at: str

# Profile endpoints
@router.get("/profile", response_model=UserProfile)
async def get_user_profile(current_user: dict = Depends(get_current_user)):
    """Get user profile."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service not available"
        )
    
    profile = await supabase_service.get_user_profile(current_user["id"])
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Profile not found"
        )
    return profile

@router.post("/profile", response_model=UserProfile)
async def create_user_profile(
    profile_data: UserProfileCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create user profile."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service not available"
        )
    
    data = profile_data.model_dump()
    data["id"] = current_user["id"]
    
    profile = await supabase_service.create_user_profile(data)
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create profile"
        )
    return profile

# Health Records endpoints
@router.get("/health-records", response_model=List[HealthRecord])
async def get_health_records(
    record_type: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Get health records for the current user."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service not available"
        )
    
    records = await supabase_service.get_health_records(
        user_id=current_user["id"], 
        record_type=record_type
    )
    return records

@router.post("/health-records", response_model=HealthRecord)
async def create_health_record(
    record: HealthRecordCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new health record."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service not available"
        )
    
    record_data = record.model_dump()
    record_data["user_id"] = current_user["id"]
    
    created_record = await supabase_service.create_health_record(record_data)
    if not created_record:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create health record"
        )
    return created_record

# Medications endpoints
@router.get("/medications", response_model=List[Medication])
async def get_medications(current_user: dict = Depends(get_current_user)):
    """Get medications for the current user."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service not available"
        )
    
    medications = await supabase_service.get_medications(user_id=current_user["id"])
    return medications

@router.post("/medications", response_model=Medication)
async def create_medication(
    medication: MedicationCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new medication record."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service not available"
        )
    
    medication_data = medication.model_dump()
    medication_data["user_id"] = current_user["id"]
    
    created_medication = await supabase_service.create_medication(medication_data)
    if not created_medication:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create medication"
        )
    return created_medication

# Appointments endpoints  
@router.get("/appointments", response_model=List[Appointment])
async def get_appointments(
    future_only: bool = False,
    current_user: dict = Depends(get_current_user)
):
    """Get appointments for the current user."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service not available"
        )
    
    appointments = await supabase_service.get_appointments(
        user_id=current_user["id"],
        future_only=future_only
    )
    return appointments

@router.post("/appointments", response_model=Appointment)
async def create_appointment(
    appointment: AppointmentCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new appointment."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Service not available"
        )
    
    appointment_data = appointment.model_dump()
    appointment_data["user_id"] = current_user["id"]
    
    created_appointment = await supabase_service.create_appointment(appointment_data)
    if not created_appointment:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create appointment"
        )
    return created_appointment