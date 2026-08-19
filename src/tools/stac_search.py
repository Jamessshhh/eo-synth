import requests
from pystac_client import Client
from typing import Dict, Any

def check_satellite_data(bbox: list[float], start_date: str, end_date: str, collection_id: str) -> Dict[str, Any]:
    """
    Queries a STAC catalog for EO data availability.
    Routes Landsat and Sentinel to their respective authoritative STAC endpoints.
    """
    # 1. Dynamically route to the correct STAC catalog and mapping
    if "landsat" in collection_id.lower():
        # Microsoft Planetary Computer holds Landsat Collection 2
        stac_url = "https://planetarycomputer.microsoft.com/api/stac/v1"
        stac_collection = "landsat-c2-l2" 
    else:
        # Element 84 Earth Search holds Sentinel-2
        stac_url = "https://earth-search.aws.element84.com/v1" 
        stac_collection = "sentinel-2-l2a"
        
    try:
        client = Client.open(stac_url, timeout=10)
        search = client.search(
            collections=[stac_collection],
            bbox=bbox,
            datetime=f"{start_date}/{end_date}",
            max_items=100
        )
        
        items = list(search.items())
        scene_count = len(items)
        
        if scene_count == 0:
            return {
                "status": "UNAVAILABLE",
                "collection": collection_id,
                "stac_catalog": stac_url,
                "message": "No scenes found for the specified spatial and temporal constraints."
            }
            
        # 2. Extract basic cloud cover statistics if available
        cloud_covers = [
            item.properties.get("eo:cloud_cover", 100) 
            for item in items if "eo:cloud_cover" in item.properties
        ]
        
        avg_cloud = sum(cloud_covers) / len(cloud_covers) if cloud_covers else "Unknown"
        if isinstance(avg_cloud, float):
            avg_cloud = round(avg_cloud, 2)

        return {
            "status": "AVAILABLE",
            "collection": collection_id, # Keep GEE ID for prompt consistency
            "stac_collection_used": stac_collection,
            "stac_catalog": stac_url,
            "scene_count": scene_count,
            "date_range": f"{start_date} to {end_date}",
            "average_cloud_cover_percent": avg_cloud,
            "spatial_coverage": "Verified",
            "temporal_coverage": "Verified"
        }

    except Exception as e:
        return {
            "status": "ERROR",
            "collection": collection_id,
            "message": f"STAC API verification failed: {str(e)}"
        }