"""Geospatial service for finding nearby healthcare facilities."""

import structlog
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
import httpx

from app.config import settings

logger = structlog.get_logger()

router = APIRouter()

# Pydantic models
class LocationInput(BaseModel):
    latitude: float = Field(..., description="Patient's latitude")
    longitude: float = Field(..., description="Patient's longitude")

class HealthcareService(BaseModel):
    name: str = Field(..., description="Name of the healthcare facility")
    address: str = Field(..., description="Address of the facility")
    contact: Optional[str] = Field(None, description="Contact information")

@router.post("/find-nearby-services", response_model=List[HealthcareService])
async def find_nearby_services(location: LocationInput):
    """Find nearby healthcare services using OpenStreetMap."""
    overpass_url = "http://overpass-api.de/api/interpreter"
    # Query for healthcare facilities (hospitals, clinics, doctors) and pharmacies
    overpass_query = f"""[out:json];
(
  node["amenity"="hospital"](around:5000,{location.latitude},{location.longitude});
  node["amenity"="clinic"](around:5000,{location.latitude},{location.longitude});
  node["amenity"="doctors"](around:5000,{location.latitude},{location.longitude});
  node["amenity"="pharmacy"](around:5000,{location.latitude},{location.longitude});
);
out body;"""

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(overpass_url, data=overpass_query)
            response.raise_for_status()
            data = response.json()

        services = []
        for element in data.get("elements", []):
            tags = element.get("tags", {})
            name = tags.get("name", "N/A")
            address = f"{tags.get('addr:street', '')} {tags.get('addr:housenumber', '')}, {tags.get('addr:city', '')}"
            contact = tags.get("phone") or tags.get("contact:phone")
            services.append(HealthcareService(name=name, address=address, contact=contact))

        return services

    except httpx.HTTPStatusError as e:
        logger.error("Failed to query OpenStreetMap API", error=str(e))
        raise HTTPException(status_code=503, detail="Error connecting to location services")
    except Exception as e:
        logger.error("Failed to find nearby services", error=str(e))
        raise HTTPException(status_code=500, detail="Failed to process location data")
