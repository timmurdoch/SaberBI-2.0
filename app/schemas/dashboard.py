"""
Pydantic schemas for dashboard management.
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime


class DashboardCreate(BaseModel):
    """Schema for creating a new dashboard."""
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    layout_config: Optional[Dict[str, Any]] = None


class DashboardUpdate(BaseModel):
    """Schema for updating a dashboard."""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    layout_config: Optional[Dict[str, Any]] = None


class DashboardChartCreate(BaseModel):
    """Schema for creating a dashboard chart."""
    chart_config: Dict[str, Any] = Field(..., description="Chart configuration (type, data source, query, styling)")
    position: Dict[str, Any] = Field(..., description="Position on grid (x, y, width, height)")


class DashboardChartResponse(BaseModel):
    """Schema for dashboard chart in responses."""
    id: int
    dashboard_id: int
    chart_config: Dict[str, Any]
    position: Dict[str, Any]
    created_at: datetime

    class Config:
        from_attributes = True


class DashboardResponse(BaseModel):
    """Schema for dashboard in responses."""
    id: int
    name: str
    description: Optional[str]
    client_id: str
    layout_config: Optional[Dict[str, Any]]
    charts: List[DashboardChartResponse]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChartDataRequest(BaseModel):
    """Schema for executing chart query."""
    query: Optional[str] = None
    params: Optional[Dict[str, Any]] = None
