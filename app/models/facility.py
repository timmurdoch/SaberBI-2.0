"""
Sports facility model with geospatial capabilities.
"""
from sqlalchemy import Column, Integer, String, DateTime, JSON
from geoalchemy2 import Geometry
from datetime import datetime
from app.database import Base


class SportsFacility(Base):
    """Sports facility with location and metadata."""

    __tablename__ = "sports_facilities"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    facility_type = Column(String, nullable=False)

    # PostGIS geometry column for point location (WGS84)
    location = Column(Geometry(geometry_type='POINT', srid=4326), nullable=False)

    # Client isolation for multi-tenancy
    client_id = Column(String, nullable=False, index=True)

    # Flexible metadata storage
    additional_data = Column(JSON, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<SportsFacility(id={self.id}, name='{self.name}', type='{self.facility_type}')>"
