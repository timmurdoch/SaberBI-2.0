"""
Pydantic schemas for dataset management.
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class DataSourceCreate(BaseModel):
    """Schema for creating a new dataset."""
    name: str = Field(..., min_length=1, max_length=200)
    client_id: str = Field(..., min_length=1, max_length=100)


class DataSourceResponse(BaseModel):
    """Schema for dataset in responses."""
    id: int
    name: str
    client_id: str
    table_name: str
    row_count: int
    column_count: int
    column_metadata: Optional[Dict[str, Any]]
    upload_date: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class DataQueryRequest(BaseModel):
    """Schema for SQL query request."""
    query: str = Field(..., min_length=1, max_length=10000)
    limit: Optional[int] = Field(default=1000, ge=1, le=10000)


class DataQueryResponse(BaseModel):
    """Schema for query results."""
    columns: List[str]
    rows: List[Dict[str, Any]]
    row_count: int
    execution_time_ms: float


class ChoroplethRequest(BaseModel):
    """Schema for choropleth data generation."""
    table_name: str = Field(..., min_length=1, max_length=200)
    geo_field: str = Field(..., min_length=1, max_length=100)
    aggregation: str = Field(..., pattern=r'^(COUNT|SUM|AVG)$')
    value_field: Optional[str] = None
    geo_type: str = Field(..., min_length=1, max_length=50)


class DataPreviewRequest(BaseModel):
    """Schema for dataset preview request."""
    limit: int = Field(default=100, ge=1, le=1000)
