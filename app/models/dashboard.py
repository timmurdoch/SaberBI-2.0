"""
Dashboard and chart models for creating custom visualizations.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Dashboard(Base):
    """Dashboard containing multiple charts."""

    __tablename__ = "dashboards"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    client_id = Column(String, nullable=False, index=True)

    # Grid layout configuration
    layout_config = Column(JSON, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    charts = relationship("DashboardChart", back_populates="dashboard", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Dashboard(id={self.id}, name='{self.name}')>"


class DashboardChart(Base):
    """Individual chart within a dashboard."""

    __tablename__ = "dashboard_charts"

    id = Column(Integer, primary_key=True, index=True)
    dashboard_id = Column(Integer, ForeignKey("dashboards.id", ondelete="CASCADE"), nullable=False)

    # Chart configuration (type, data source, SQL query, styling)
    chart_config = Column(JSON, nullable=False)

    # Position on dashboard grid
    position = Column(JSON, nullable=False)  # {x, y, width, height}

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    dashboard = relationship("Dashboard", back_populates="charts")

    def __repr__(self):
        return f"<DashboardChart(id={self.id}, dashboard_id={self.dashboard_id})>"
