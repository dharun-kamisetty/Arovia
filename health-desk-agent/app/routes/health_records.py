"""Health records management routes."""

import structlog
from typing import List, Optional, Union
from datetime import date, datetime
from uuid import UUID
from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel, Field

from app.services.supabase_service import supabase_service
# from app.routes.auth import get_current_user
# Use mock auth for testing
def get_current_user():
    return {
        "id": "test_user_id_123",
        "email": "test@example.com",
        "full_name": "Test User"
    }

logger = structlog.get_logger()

router = APIRouter()

# Pydantic models
class HealthRecordBase(BaseModel):
    pass
    # record_type: str = Field(..., alias="type", description="Type of health record")
    # title: str = Field(..., description="Title of the record")
    # description: Optional[str] = Field(None, description="Detailed description")
    # data: Optional[dict] = Field(None, description="Additional structured data")
    # date: date = Field(..., description="Date of the record")

class HealthRecordCreate(HealthRecordBase):
    pass

class HealthRecordUpdate(BaseModel):
    record_type: Optional[str] = Field(None, alias="type")
    title: Optional[str] = None
    description: Optional[str] = None
    data: Optional[dict] = None
    date: Optional[date] = None

class HealthRecord(HealthRecordBase):
    id: str
    user_id: str
    created_at: str
    updated_at: str

class MedicationBase(BaseModel):
    name: str = Field(..., description="Medication name")
    dosage: str = Field(..., description="Dosage information")
    frequency: str = Field(..., description="Frequency of intake")
    start_date: date = Field(..., description="Start date")
    end_date: Optional[date] = Field(None, description="End date")
    prescribing_doctor: str = Field(..., description="Prescribing doctor")
    notes: Optional[str] = Field(None, description="Additional notes")
    is_active: bool = Field(True, description="Whether medication is active")

class MedicationCreate(MedicationBase):
    pass

class MedicationUpdate(BaseModel):
    name: Optional[str] = None
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    prescribing_doctor: Optional[str] = None
    notes: Optional[str] = None
    is_active: Optional[bool] = None

class Medication(MedicationBase):
    id: str
    user_id: str
    created_at: str
    updated_at: str

class AppointmentBase(BaseModel):
    title: str = Field(..., description="Appointment title")
    description: Optional[str] = Field(None, description="Appointment description")
    doctor_name: str = Field(..., description="Doctor name")
    appointment_date: date = Field(..., description="Appointment date")
    appointment_time: str = Field(..., description="Appointment time")
    location: str = Field(..., description="Appointment location")
    appointment_type: str = Field(..., alias="type", description="Type of appointment")
    status: str = Field("scheduled", description="Appointment status")

class AppointmentCreate(AppointmentBase):
    pass

class AppointmentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    doctor_name: Optional[str] = None
    appointment_date: Optional[date] = None
    appointment_time: Optional[str] = None
    location: Optional[str] = None
    appointment_type: Optional[str] = Field(None, alias="type")
    status: Optional[str] = None

class Appointment(AppointmentBase):
    id: str
    user_id: str
    created_at: str
    updated_at: str

# Health Records endpoints
@router.get("/health-records", response_model=List[HealthRecord])
async def get_health_records(
    record_type: Optional[str] = None,
    current_user: dict = Depends(get_current_user)
):
    """Get all health records for the current user."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        records = await supabase_service.get_health_records(
            user_id=current_user["id"],
            record_type=record_type
        )
        return records
    except Exception as e:
        logger.error("Failed to get health records", user_id=current_user["id"], error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve health records"
        )

@router.post("/health-records", response_model=HealthRecord)
async def create_health_record(
    record: HealthRecordCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new health record."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        record_data = record.model_dump()
        record_data["user_id"] = current_user["id"]
        
        created_record = await supabase_service.create_health_record(record_data)
        if not created_record:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create health record"
            )
        
        return created_record
    except Exception as e:
        logger.error("Failed to create health record", user_id=current_user["id"], error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create health record"
        )

@router.put("/health-records/{record_id}", response_model=HealthRecord)
async def update_health_record(
    record_id: str,
    record: HealthRecordUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update a health record."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        updates = {k: v for k, v in record.model_dump().items() if v is not None}
        
        updated_record = await supabase_service.update_health_record(record_id, updates)
        if not updated_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Health record not found"
            )
        
        return updated_record
    except Exception as e:
        logger.error("Failed to update health record", record_id=record_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update health record"
        )

@router.delete("/health-records/{record_id}")
async def delete_health_record(
    record_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a health record."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        success = await supabase_service.delete_health_record(record_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Health record not found"
            )
        
        return {"message": "Health record deleted successfully"}
    except Exception as e:
        logger.error("Failed to delete health record", record_id=record_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete health record"
        )

# Medications endpoints
@router.get("/medications", response_model=List[Medication])
async def get_medications(
    active_only: bool = False,
    current_user: dict = Depends(get_current_user)
):
    """Get all medications for the current user."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        medications = await supabase_service.get_medications(
            user_id=current_user["id"],
            active_only=active_only
        )
        return medications
    except Exception as e:
        logger.error("Failed to get medications", user_id=current_user["id"], error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve medications"
        )

@router.post("/medications", response_model=Medication)
async def create_medication(
    medication: MedicationCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new medication record."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        medication_data = medication.model_dump()
        medication_data["user_id"] = current_user["id"]
        
        created_medication = await supabase_service.create_medication(medication_data)
        if not created_medication:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create medication record"
            )
        
        return created_medication
    except Exception as e:
        logger.error("Failed to create medication", user_id=current_user["id"], error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create medication record"
        )

@router.put("/medications/{medication_id}", response_model=Medication)
async def update_medication(
    medication_id: str,
    medication: MedicationUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update a medication record."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        updates = {k: v for k, v in medication.model_dump().items() if v is not None}
        
        updated_medication = await supabase_service.update_medication(medication_id, updates)
        if not updated_medication:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Medication record not found"
            )
        
        return updated_medication
    except Exception as e:
        logger.error("Failed to update medication", medication_id=medication_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update medication record"
        )

@router.delete("/medications/{medication_id}")
async def delete_medication(
    medication_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete a medication record."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        success = await supabase_service.delete_medication(medication_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Medication record not found"
            )
        
        return {"message": "Medication record deleted successfully"}
    except Exception as e:
        logger.error("Failed to delete medication", medication_id=medication_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete medication record"
        )

# Appointments endpoints
@router.get("/appointments", response_model=List[Appointment])
async def get_appointments(
    future_only: bool = False,
    current_user: dict = Depends(get_current_user)
):
    """Get all appointments for the current user."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        appointments = await supabase_service.get_appointments(
            user_id=current_user["id"],
            future_only=future_only
        )
        return appointments
    except Exception as e:
        logger.error("Failed to get appointments", user_id=current_user["id"], error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve appointments"
        )

@router.post("/appointments", response_model=Appointment)
async def create_appointment(
    appointment: AppointmentCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new appointment."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        appointment_data = appointment.model_dump()
        appointment_data["user_id"] = current_user["id"]
        
        created_appointment = await supabase_service.create_appointment(appointment_data)
        if not created_appointment:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create appointment"
            )
        
        return created_appointment
    except Exception as e:
        logger.error("Failed to create appointment", user_id=current_user["id"], error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create appointment"
        )

@router.put("/appointments/{appointment_id}", response_model=Appointment)
async def update_appointment(
    appointment_id: str,
    appointment: AppointmentUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update an appointment."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        updates = {k: v for k, v in appointment.model_dump().items() if v is not None}
        
        updated_appointment = await supabase_service.update_appointment(appointment_id, updates)
        if not updated_appointment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appointment not found"
            )
        
        return updated_appointment
    except Exception as e:
        logger.error("Failed to update appointment", appointment_id=appointment_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update appointment"
        )

@router.delete("/appointments/{appointment_id}")
async def delete_appointment(
    appointment_id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete an appointment."""
    if not supabase_service.is_available():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Health records service is not available"
        )
    
    try:
        success = await supabase_service.delete_appointment(appointment_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Appointment not found"
            )
        
        return {"message": "Appointment deleted successfully"}
    except Exception as e:
        logger.error("Failed to delete appointment", appointment_id=appointment_id, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete appointment"
        )