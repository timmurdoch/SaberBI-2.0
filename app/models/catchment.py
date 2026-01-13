"""
Catchment analysis results model for storing isochrone data.
"""
from sqlalchemy import Column, Integer, String, DateTime, JSON, ForeignKey
from geoalchemy2 import Geometry
from datetime import datetime
from app.database import Base


class CatchmentResult(Base):
    """Stored catchment analysis results with population data."""

    __tablename__ = "catchment_results"

    id = Column(Integer, primary_key=True, index=True)
    facility_id = Column(Integer, ForeignKey("sports_facilities.id", ondelete="CASCADE"), nullable=False, index=True)

    # Travel parameters
    travel_mode = Column(String, nullable=False)  # 'auto', 'bicycle', 'pedestrian'
    travel_time = Column(Integer, nullable=False)  # Minutes

    # Isochrone polygon geometry
    isochrone_geom = Column(Geometry(geometry_type='POLYGON', srid=4326), nullable=True)

    # Population analysis results
    population = Column(Integer, nullable=False, default=0)
    mesh_blocks_affected = Column(JSON, nullable=True)  # List of mesh block IDs

    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<CatchmentResult(facility_id={self.facility_id}, mode='{self.travel_mode}', time={self.travel_time}min, pop={self.population})>"
