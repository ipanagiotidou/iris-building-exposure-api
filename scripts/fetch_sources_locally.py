from pathlib import Path
import os


from app.sources.bag.adapter import BAGBuildingAdapter
from app.sources.osm.adapter import OSMBuildingAdapter

from app.schemas.bounding_box import BoundingBox
from app.core.config import settings 

import logging
from app.core.logging_config import setup_logging
from app.sources.osm.normalize import _normalize_osm_gdf
from app.sources.bag.normalize import _normalize_bag_gdf

# setup
# setup_logging(logging.DEBUG) 
setup_logging(logging.WARNING) 



# bbox taken by URL in PDOK website - when choosing polygon 
bbox = BoundingBox(
    west=6.847821109563105,
    south=53.32142306211949,
    east=6.849652432090925,
    north=53.322368242387824,
)



# # # ==========================================
# # # 1. BAG
# # # ==========================================

# # Fetch and turn into GDF & Save locally 
bag_gdf = BAGBuildingAdapter().fetch_buildings(bbox= bbox)
# bag_gdf.to_file(settings.raw_data_dir / 'bag_fetched.geojson', driver='GeoJSON')  

print(bag_gdf.columns)

# # # Normalize it ! 
normalized_bag_gdf = _normalize_bag_gdf(bag_gdf)
print(normalized_bag_gdf.head())


# # # # ==========================================
# # # # 2. OSM
# # # # ==========================================

# Fetch gdf & Save locally 
# osm_gdf = OSMBuildingAdapter().fetch_buildings(bbox= bbox)
# osm_gdf.to_file(settings.raw_data_dir / 'osm_fetched.geojson', driver='GeoJSON')  

# print(osm_gdf.head())

# # # Normalize it ! 
# normalized_osm_gdf = _normalize_osm_gdf(osm_gdf)
# print(normalized_osm_gdf.head())


