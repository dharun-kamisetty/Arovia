"""Triage service for patient symptom analysis."""

import structlog
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional

from app.routes.ai import AIResponse, SymptomInput, analyze_symptoms

logger = structlog.get_logger()

router = APIRouter()

# Pydantic models
class TriageInput(BaseModel):
    symptoms: str = Field(..., description="Patient's symptoms")
    patient_id: str = Field(..., description="Patient's ID")

class TriageResult(BaseModel):
    condition: str = Field(..., description="Probable condition")
    urgency: str = Field(..., description="Urgency level")
    recommendations: List[str] = Field(..., description="Recommended actions")

@router.post("/perform-triage", response_model=TriageResult)
async def perform_triage(input_data: TriageInput):
    """Perform triage based on patient symptoms."""
    try:
        symptom_input = SymptomInput(symptoms=input_data.symptoms)
        ai_response = await analyze_symptoms(symptom_input)
        
        return TriageResult(
            condition=ai_response.condition,
            urgency=ai_response.urgency,
            recommendations=ai_response.recommendations
        )

    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error("Failed to perform triage", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to process triage request")
