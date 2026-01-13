"""
Geospatial validation for coordinates and geometries.
"""
from typing import Tuple, Optional
from config.settings import settings


class GeoValidator:
    """Validates geospatial data (coordinates, geometries)."""

    def __init__(self):
        self.bbox_mode = settings.BBOX_VALIDATION_MODE

        # Australia bounding box
        self.aus_bbox = {
            "min_lon": settings.AUSTRALIA_BBOX_MIN_LON,
            "max_lon": settings.AUSTRALIA_BBOX_MAX_LON,
            "min_lat": settings.AUSTRALIA_BBOX_MIN_LAT,
            "max_lat": settings.AUSTRALIA_BBOX_MAX_LAT
        }

    def validate_latitude(self, lat: float) -> Tuple[bool, Optional[str]]:
        """
        Validate latitude value.

        Args:
            lat: Latitude in decimal degrees

        Returns:
            (is_valid, error_message) tuple
        """
        if not isinstance(lat, (int, float)):
            return False, "Latitude must be a number"

        if lat < -90.0 or lat > 90.0:
            return False, f"Latitude {lat} is out of valid range (-90 to 90 degrees)"

        # Check for "Null Island" (0, 0) - often indicates data error
        if lat == 0.0:
            return False, "Latitude is 0 (possible data error or 'Null Island')"

        return True, None

    def validate_longitude(self, lon: float) -> Tuple[bool, Optional[str]]:
        """
        Validate longitude value.

        Args:
            lon: Longitude in decimal degrees

        Returns:
            (is_valid, error_message) tuple
        """
        if not isinstance(lon, (int, float)):
            return False, "Longitude must be a number"

        if lon < -180.0 or lon > 180.0:
            return False, f"Longitude {lon} is out of valid range (-180 to 180 degrees)"

        # Check for "Null Island"
        if lon == 0.0:
            return False, "Longitude is 0 (possible data error or 'Null Island')"

        return True, None

    def validate_coordinate_pair(
        self,
        lat: float,
        lon: float,
        check_bbox: bool = True
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate latitude/longitude pair.

        Args:
            lat: Latitude in decimal degrees
            lon: Longitude in decimal degrees
            check_bbox: Whether to check against bounding box

        Returns:
            (is_valid, error_message) tuple
        """
        # Validate latitude
        is_valid, error = self.validate_latitude(lat)
        if not is_valid:
            return False, error

        # Validate longitude
        is_valid, error = self.validate_longitude(lon)
        if not is_valid:
            return False, error

        # Check for swapped coordinates (common error)
        if abs(lat) > 90 or abs(lon) > 180:
            return False, "Coordinates may be swapped (latitude/longitude)"

        # Check bounding box if enabled
        if check_bbox and self.bbox_mode == "australia":
            if not self.is_within_australia(lat, lon):
                return False, f"Coordinates ({lat}, {lon}) are outside Australia bounding box"

        return True, None

    def is_within_australia(self, lat: float, lon: float) -> bool:
        """
        Check if coordinates are within Australia bounding box.

        Args:
            lat: Latitude in decimal degrees
            lon: Longitude in decimal degrees

        Returns:
            True if within Australia bounds
        """
        return (
            self.aus_bbox["min_lat"] <= lat <= self.aus_bbox["max_lat"] and
            self.aus_bbox["min_lon"] <= lon <= self.aus_bbox["max_lon"]
        )

    def validate_precision(self, lat: float, lon: float) -> Tuple[bool, Optional[str]]:
        """
        Validate coordinate precision (up to 8 decimal places for ~1mm accuracy).

        Args:
            lat: Latitude
            lon: Longitude

        Returns:
            (is_valid, warning_message) tuple
        """
        lat_str = str(lat)
        lon_str = str(lon)

        # Count decimal places
        lat_decimals = len(lat_str.split('.')[-1]) if '.' in lat_str else 0
        lon_decimals = len(lon_str.split('.')[-1]) if '.' in lon_str else 0

        if lat_decimals > 8 or lon_decimals > 8:
            return False, "Coordinate precision exceeds 8 decimal places (unnecessary precision)"

        return True, None

    def validate_wkt_geometry(self, wkt: str) -> Tuple[bool, Optional[str]]:
        """
        Validate WKT (Well-Known Text) geometry string.

        Args:
            wkt: WKT geometry string

        Returns:
            (is_valid, error_message) tuple
        """
        if not wkt or not isinstance(wkt, str):
            return False, "WKT geometry is empty or invalid"

        # Check for basic WKT format
        valid_types = ["POINT", "LINESTRING", "POLYGON", "MULTIPOINT", "MULTILINESTRING", "MULTIPOLYGON"]

        wkt_upper = wkt.strip().upper()
        if not any(wkt_upper.startswith(geom_type) for geom_type in valid_types):
            return False, "Invalid WKT geometry type"

        # Check for balanced parentheses
        if wkt.count('(') != wkt.count(')'):
            return False, "Unbalanced parentheses in WKT geometry"

        return True, None

    def estimate_geometry_complexity(self, wkt: str) -> int:
        """
        Estimate geometry complexity by counting coordinate pairs.

        Args:
            wkt: WKT geometry string

        Returns:
            Approximate number of vertices
        """
        # Simple estimation by counting commas
        return wkt.count(',') + 1

    def validate_bbox(
        self,
        min_lat: float,
        max_lat: float,
        min_lon: float,
        max_lon: float
    ) -> Tuple[bool, Optional[str]]:
        """
        Validate bounding box coordinates.

        Args:
            min_lat, max_lat: Latitude range
            min_lon, max_lon: Longitude range

        Returns:
            (is_valid, error_message) tuple
        """
        # Validate each coordinate
        for lat in [min_lat, max_lat]:
            is_valid, error = self.validate_latitude(lat)
            if not is_valid:
                return False, error

        for lon in [min_lon, max_lon]:
            is_valid, error = self.validate_longitude(lon)
            if not is_valid:
                return False, error

        # Check that min < max
        if min_lat >= max_lat:
            return False, "Minimum latitude must be less than maximum latitude"

        if min_lon >= max_lon:
            return False, "Minimum longitude must be less than maximum longitude"

        return True, None


# Global validator instance
geo_validator = GeoValidator()
