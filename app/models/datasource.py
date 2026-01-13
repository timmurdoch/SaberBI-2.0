"""
Dataset metadata model for uploaded CSV/shapefile/GeoJSON data.
"""
from sqlalchemy import Column, Integer, String, DateTime, JSON
from datetime import datetime
from app.database import Base


class DataSource(Base):
    """Metadata for uploaded datasets."""

    __tablename__ = "data_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)  # User-friendly name
    client_id = Column(String, nullable=False, index=True)  # Owner
    table_name = Column(String, nullable=False, unique=True)  # Generated table name

    # Dataset statistics
    row_count = Column(Integer, nullable=False, default=0)
    column_count = Column(Integer, nullable=False, default=0)

    # Column metadata: names, types, constraints
    column_metadata = Column(JSON, nullable=True)

    # Timestamps
    upload_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f"<DataSource(id={self.id}, name='{self.name}', table='{self.table_name}')>"
