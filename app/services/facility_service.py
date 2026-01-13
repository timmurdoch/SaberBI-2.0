"""
Service layer for sports facility operations.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from geoalchemy2.functions import ST_SetSRID, ST_MakePoint, ST_DWithin, ST_Distance, ST_AsText, ST_X, ST_Y
from app.models.facility import SportsFacility
from app.schemas.facility import FacilityCreate, FacilityUpdate
import logging

logger = logging.getLogger(__name__)


class FacilityService:
    """Business logic for facility management."""

    @staticmethod
    def create_facility(db: Session, facility_data: FacilityCreate) -> SportsFacility:
        """
        Create a new sports facility.

        Args:
            db: Database session
            facility_data: Facility creation data

        Returns:
            Created facility object
        """
        # Create PostGIS point geometry from lat/lon
        facility = SportsFacility(
            name=facility_data.name,
            facility_type=facility_data.facility_type,
            location=f'SRID=4326;POINT({facility_data.longitude} {facility_data.latitude})',
            client_id=facility_data.client_id,
            additional_data=facility_data.additional_data
        )

        db.add(facility)
        db.commit()
        db.refresh(facility)

        logger.info(f"Created facility: {facility.id} ({facility.name})")
        return facility

    @staticmethod
    def get_facility(db: Session, facility_id: int) -> Optional[SportsFacility]:
        """Get facility by ID."""
        return db.query(SportsFacility).filter(SportsFacility.id == facility_id).first()

    @staticmethod
    def get_facilities(
        db: Session,
        client_id: Optional[str] = None,
        facility_type: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[SportsFacility]:
        """
        Get list of facilities with optional filtering.

        Args:
            db: Database session
            client_id: Filter by client
            facility_type: Filter by facility type
            skip: Number of records to skip
            limit: Maximum number of records to return

        Returns:
            List of facilities
        """
        query = db.query(SportsFacility)

        if client_id:
            query = query.filter(SportsFacility.client_id == client_id)

        if facility_type:
            query = query.filter(SportsFacility.facility_type == facility_type)

        return query.offset(skip).limit(limit).all()

    @staticmethod
    def get_facilities_within_radius(
        db: Session,
        latitude: float,
        longitude: float,
        radius_km: float,
        client_id: Optional[str] = None
    ) -> List[dict]:
        """
        Get facilities within radius of a point.

        Args:
            db: Database session
            latitude: Center point latitude
            longitude: Center point longitude
            radius_km: Search radius in kilometers
            client_id: Optional client filter

        Returns:
            List of facilities with distance information
        """
        # Create point geometry for search center
        center_point = ST_SetSRID(ST_MakePoint(longitude, latitude), 4326)

        # Query facilities within radius (convert km to meters for PostGIS)
        query = db.query(
            SportsFacility,
            ST_Distance(
                SportsFacility.location.cast(Geography),
                center_point.cast(Geography)
            ).label('distance_m')
        ).filter(
            ST_DWithin(
                SportsFacility.location.cast(Geography),
                center_point.cast(Geography),
                radius_km * 1000  # Convert km to meters
            )
        )

        if client_id:
            query = query.filter(SportsFacility.client_id == client_id)

        # Order by distance
        query = query.order_by('distance_m')

        results = []
        for facility, distance in query.all():
            results.append({
                'facility': facility,
                'distance_km': distance / 1000  # Convert meters to km
            })

        return results

    @staticmethod
    def update_facility(
        db: Session,
        facility_id: int,
        facility_data: FacilityUpdate
    ) -> Optional[SportsFacility]:
        """
        Update existing facility.

        Args:
            db: Database session
            facility_id: Facility ID
            facility_data: Update data

        Returns:
            Updated facility or None if not found
        """
        facility = db.query(SportsFacility).filter(SportsFacility.id == facility_id).first()

        if not facility:
            return None

        # Update fields if provided
        if facility_data.name is not None:
            facility.name = facility_data.name

        if facility_data.facility_type is not None:
            facility.facility_type = facility_data.facility_type

        if facility_data.latitude is not None and facility_data.longitude is not None:
            facility.location = f'SRID=4326;POINT({facility_data.longitude} {facility_data.latitude})'

        if facility_data.additional_data is not None:
            facility.additional_data = facility_data.additional_data

        db.commit()
        db.refresh(facility)

        logger.info(f"Updated facility: {facility.id}")
        return facility

    @staticmethod
    def delete_facility(db: Session, facility_id: int) -> bool:
        """
        Delete facility.

        Args:
            db: Database session
            facility_id: Facility ID

        Returns:
            True if deleted, False if not found
        """
        facility = db.query(SportsFacility).filter(SportsFacility.id == facility_id).first()

        if not facility:
            return False

        db.delete(facility)
        db.commit()

        logger.info(f"Deleted facility: {facility_id}")
        return True

    @staticmethod
    def get_facility_with_coordinates(db: Session, facility_id: int) -> Optional[dict]:
        """
        Get facility with extracted lat/lon coordinates.

        Args:
            db: Database session
            facility_id: Facility ID

        Returns:
            Facility data with lat/lon or None
        """
        facility = db.query(SportsFacility).filter(SportsFacility.id == facility_id).first()

        if not facility:
            return None

        # Extract lat/lon from PostGIS geometry
        lon = db.scalar(ST_X(facility.location))
        lat = db.scalar(ST_Y(facility.location))

        return {
            'id': facility.id,
            'name': facility.name,
            'facility_type': facility.facility_type,
            'latitude': lat,
            'longitude': lon,
            'client_id': facility.client_id,
            'additional_data': facility.additional_data,
            'created_at': facility.created_at,
            'updated_at': facility.updated_at
        }
