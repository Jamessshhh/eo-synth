from geopy.geocoders import Nominatim

def resolve_bounding_box(location_name: str) -> list[float]:
    """
    Resolves a location name into a STAC-compatible bounding box [min_lon, min_lat, max_lon, max_lat].
    Defaults to Kathmandu Valley if geocoding fails.
    """
    try:
        geolocator = Nominatim(user_agent="geoai_multi_agent_system")
        location = geolocator.geocode(location_name)
        if location and "boundingbox" in location.raw:
            raw_bbox = location.raw["boundingbox"]
            # Nominatim format: [min_lat, max_lat, min_lon, max_lon]
            # STAC format: [min_lon, min_lat, max_lon, max_lat]
            return [
                float(raw_bbox[2]),
                float(raw_bbox[0]),
                float(raw_bbox[3]),
                float(raw_bbox[1])
            ]
    except Exception as e:
        print(f"Geocoding fallback triggered due to: {e}")
        
    # Default fallback for Kathmandu Valley
    return [85.2, 27.6, 85.4, 27.8]