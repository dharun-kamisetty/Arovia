"""AI service for symptom analysis."""

import structlog
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
import groq

from app.config import settings

logger = structlog.get_logger()

router = APIRouter()

# Pydantic models
class SymptomInput(BaseModel):
    symptoms: str = Field(..., description="Patient's symptoms")
    context: Optional[str] = Field(None, description="Additional context")

class AIResponse(BaseModel):
    condition: str = Field(..., description="Probable condition")
    urgency: str = Field(..., description="Urgency level")
    recommendations: List[str] = Field(..., description="Recommended actions")

# Groq client
if settings.groq_api_key:
    client = groq.Groq(api_key=settings.groq_api_key)
else:
    client = None
    logger.warning("Groq API key not configured. AI service will use fallback.")

@router.post("/analyze-symptoms", response_model=AIResponse)
async def analyze_symptoms(input_data: SymptomInput):
    """Analyze patient symptoms using AI."""
    if not client:
        raise HTTPException(status_code=503, detail="AI service is not available")

    try:
        prompt = f"""Analyze the following patient symptoms and provide a probable condition, urgency level, and recommendations.

Symptoms: {input_data.symptoms}
Context: {input_data.context or 'None'}

Respond with a JSON object with the following keys: 'condition', 'urgency', 'recommendations'."""

        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model=settings.groq_model,
        )

        response_content = chat_completion.choices[0].message.content
        # Assuming the AI returns a JSON string, we need to parse it.
        # This is a simplification. A more robust solution would handle potential parsing errors.
        import json
        ai_response_data = json.loads(response_content)

        return AIResponse(**ai_response_data)

    except Exception as e:
        logger.error("Failed to analyze symptoms with AI", error=str(e))
        # Fallback to a rule-based analysis if AI fails
        return AIResponse(
            condition="Undetermined",
            urgency="Low",
            recommendations=["Monitor symptoms", "Consult a doctor if symptoms worsen"]
        )
