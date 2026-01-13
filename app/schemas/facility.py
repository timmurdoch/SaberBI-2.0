"""
Pydantic schemas for sports facility management.
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, Dict, Any
from datetime import datetime


class FacilityCreate(BaseModel):
    """Schema for creating a new facility."""
    name: str = Field(..., min_length=1, max_length=200)
    facility_type: str = Field(..., min_length=1, max_length=100)
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    client_id: str = Field(..., min_length=1, max_length=100)
    additional_data: Optional[Dict[str, Any]] = None

    @validator('latitude')
    def validate_latitude(cls, v):
        """Validate latitude is within valid range."""
        if v < -90.0 or v > 90.0:
            raise ValueError('Latitude must be between -90 and 90 degrees')
        return v

    @validator('longitude')
    def validate_longitude(cls, v):
        """Validate longitude is within valid range."""
        if v < -180.0 or v > 180.0:
            raise ValueError('Longitude must be between -180 and 180 degrees')
        return v


class FacilityUpdate(BaseModel):
    """Schema for updating a facility (all fields optional)."""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    facility_type: Optional[str] = Field(None, min_length=1, max_length=100)
    latitude: Optional[float] = Field(None, ge=-90.0, le=90.0)
    longitude: Optional[float] = Field(None, ge=-180.0, le=180.0)
    additional_data: Optional[Dict[str, Any]] = None


class FacilityResponse(BaseModel):
    """Schema for facility in responses."""
    id: int
    name: str
    facility_type: str
    latitude: float
    longitude: float
    client_id: str
    additional_data: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class FacilityFilter(BaseModel):
    """Schema for filtering facilities."""
    client_id: Optional[str] = None
    facility_type: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    radius_km: Optional[float] = Field(None, gt=0, le=1000)
    min_lat: Optional[float] = Field(None, ge=-90.0, le=90.0)
    max_lat: Optional[float] = Field(None, ge=-90.0, le=90.0)
    min_lon: Optional[float] = Field(None, ge=-180.0, le=180.0)
    max_lon: Optional[float] = Field(None, ge=-180.0, le=180.0)
