"""Referral service for generating patient referrals."""

import structlog
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional

from app.routes.services import LocationInput, HealthcareService, find_nearby_services

logger = structlog.get_logger()

router = APIRouter()

# Pydantic models
class PatientDetails(BaseModel):
    patient_id: str = Field(..., description="Patient's ID")
    latitude: float = Field(..., description="Patient's latitude")
    longitude: float = Field(..., description="Patient's longitude")

class TriageOutput(BaseModel):
    condition: str = Field(..., description="Probable condition")
    urgency: str = Field(..., description="Urgency level")

class ReferralInput(BaseModel):
    triage_output: TriageOutput = Field(..., description="Triage output")
    patient_details: PatientDetails = Field(..., description="Patient details")

class ReferralResult(BaseModel):
    referral_note: str = Field(..., description="Referral note")
    clinic_info: str = Field(..., description="Clinic information")
    appointment_instructions: str = Field(..., description="Appointment instructions")
    safety_guidelines: str = Field(..., description="Safety guidelines")

@router.post("/generate-referral", response_model=ReferralResult)
async def generate_referral(input_data: ReferralInput):
    """Generate a referral based on triage results and nearby services."""
    try:
        location = LocationInput(latitude=input_data.patient_details.latitude, longitude=input_data.patient_details.longitude)
        nearby_services = await find_nearby_services(location)

        if not nearby_services:
            raise HTTPException(status_code=404, detail="No nearby healthcare services found")

        # For simplicity, we'll just use the first service found.
        service = nearby_services[0]

        referral_note = f"Referral for patient {input_data.patient_details.patient_id} with condition: {input_data.triage_output.condition}. Urgency: {input_data.triage_output.urgency}."
        clinic_info = f"Please visit {service.name} at {service.address}. Contact: {service.contact or 'N/A'}."
        appointment_instructions = "Please call the clinic to book an appointment."
        safety_guidelines = "Follow all safety guidelines provided by the clinic."

        return ReferralResult(
            referral_note=referral_note,
            clinic_info=clinic_info,
            appointment_instructions=appointment_instructions,
            safety_guidelines=safety_guidelines
        )

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error("Failed to generate referral", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to generate referral")
