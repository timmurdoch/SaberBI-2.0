"""
Pydantic schemas for mesh block data.
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class MeshBlockCreate(BaseModel):
    """Schema for creating a mesh block."""
    mesh_block_id: str = Field(..., min_length=1, max_length=20)
    region_id: str = Field(..., min_length=1, max_length=100)
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    population: int = Field(default=0, ge=0)


class MeshBlockResponse(BaseModel):
    """Schema for mesh block in responses."""
    id: int
    mesh_block_id: str
    region_id: str
    latitude: float
    longitude: float
    population: int
    created_at: datetime

    class Config:
        from_attributes = True
