"""
Pydantic schemas for isochrone (catchment) analysis.
"""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class IsochroneRequest(BaseModel):
    """Schema for basic isochrone generation."""
    facility_ids: List[int] = Field(..., min_items=1, max_items=10)
    intervals: List[int] = Field(..., min_items=1, max_items=5)  # Time intervals in minutes
    mode: str = Field(default="auto", pattern=r'^(auto|bicycle|pedestrian)$')
    denoise: Optional[float] = Field(default=0.5, ge=0.0, le=1.0)


class PopulationCatchmentRequest(BaseModel):
    """Schema for population catchment analysis."""
    facility_ids: List[int] = Field(..., min_items=1, max_items=10)
    travel_mode: str = Field(default="auto", pattern=r'^(auto|bicycle|pedestrian)$')
    travel_times: List[int] = Field(..., min_items=1, max_items=5)  # Minutes


class PopulationCatchmentResult(BaseModel):
    """Schema for population catchment result."""
    facility_id: int
    travel_mode: str
    travel_time: int
    population: int
    mesh_blocks: List[str]
    isochrone_geojson: Optional[Dict[str, Any]]


class PopulationCatchmentResponse(BaseModel):
    """Schema for population catchment response."""
    results: List[PopulationCatchmentResult]
    total_facilities: int
    total_population: int
