"""
Australian Bureau of Statistics mesh block model for population analysis.
"""
from sqlalchemy import Column, Integer, String, DateTime
from geoalchemy2 import Geometry
from datetime import datetime
from app.database import Base


class MeshBlock(Base):
    """ABS mesh block with population data."""

    __tablename__ = "mesh_blocks"

    id = Column(Integer, primary_key=True, index=True)
    mesh_block_id = Column(String(20), unique=True, nullable=False, index=True)  # ABS identifier
    region_id = Column(String(100), nullable=False, index=True)  # Associated region (SA1, SA2, etc.)

    # Centroid location for intersection analysis
    centroid = Column(Geometry(geometry_type='POINT', srid=4326), nullable=False)

    # Population count
    population = Column(Integer, nullable=False, default=0)

    # Timestamp
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<MeshBlock(id='{self.mesh_block_id}', population={self.population})>"
