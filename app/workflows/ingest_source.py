# IMPORTANT NOTE: WORKFLOWS SHOULD BE INSIDE THE APP/, SCRIPTS SHOULD BE OUTSIDE.
# scripts are execution entry points. They INITIATE operations in your application, but they AREN'T themselves application SERVICES.


# A FEW THINGS: GENERIC MODULE - should be able to ingest anything (any source) 
# I suggest keeping workflows/ingest_source.py GENERIC, so the same workflow can ingest OSM, BAG, or another source without duplicating the orchestration logic.
# The workflow will call:
# 1. Fetch function. --> SOURCE-SPECIFIC
# 2. Normalize function. --> SOURCE-SPECIFIC
# 3. prepare_source_records() --> SERVICES/.
# 4. CRUD insertion function. --> CRUD --> communicates with the DB, and persists records in the DB.

from collections.abc import Callable

import geopandas as gpd
from sqlalchemy.orm import Session

from app.services.source_record_preparation import prepare_source_records
from app.crud.building_source import upsert_source_buildings

"""
A FEW THINGS ABOUT HOW THIS FUNCTION GETS ACCESS TO THE DATABASE.
--> The answer is: it receives a database session from another part of your application.


"""

# ARCHITECTURAL RECOMMENDATION: 
#  ----> RE-USABLE WORKFLOW (1 WORKFLOW -> MULTIPLE EXECUTION METHODS)
# 1. implement ingest_source() independently of a FastAPI endpoint. 
# Explanation: Because ingestion and API communication are two different responsibilities, and seperating them gives me more flexibility.
# Let's see the why. My application has 2 potential different purposes. 
# A. The ingestion system. 
#    - its job is to collect external datasets, transform them and store them in PostGIS.
# B. The API.
#    - Its job is to EXPOSE FUNCTIONALITY to other applications or users. 
#    - For example, return buildings, retrieve a building by ID, return information, trigger an ingestion operation IF YOU DECIDE TO SUPPORT THAT.
# CONCLUSION: These systems can work together, but they don't have to be tightly coupled. I don't need an ingestion process that is coupled to FastAPI.
#             Because what if I want to ingest data without making an HTTP request? 
#             For example, I want to (run ingestion manually from my terminal, execute it from a scheduled job, test the ingestion independently of the API).
# BENEFITS:
#          What happens if the ingestion is independent of FastAPI? 
#          -> I create a REUSABLE WORKFLOW.
#          -> Then different COMPONENTS, can call the same workflow. Simply put, 1 ingestion workflow, multiple execution methods.
#          -> execution methods: 1) Manually from terminal, 2) Scheduled execution, 3) Through FastAPI endpoint, 4) Automated testing. 

# RESPONSIBILITY: ORCHESTRATION/ COORDINATION
# This function should be responsible only for orchestrating the ingestion. Not for managing db sessions and transactions. Keeping them separate gives you more flexibility.
# RESPONSIBILITY: Coordinates fetching, normalization, preparation and CRUD. 
# COORDINATES/ ORHCESTRATES, διότι απλά τις βάζει στη σειρά. Δεν γράφει το περιεχόμενό τους. 

# Callable meaning sth that can be called ! 




def ingest_source(
        fetch_function: Callable, 
        normalize_function: Callable,
        source_dataset: str,
        country_code: str,
        session: Session,
        fetch_kwargs: dict | None = None,
) -> int:
    
    """
    Execute the ingestion workflow for a source dataset.

    Workflow:
        1. Fetch original source dataset. 
        2. Normalize source-specific data.
        3. Prepare database-ready records.
        4. Persist records through CRUD.

    Returns: 
    - Number of prepared records.

    """

    # 1. Fetch original dataset
    # NOTE: the fetched function has a bbox as argument 
    fetched_gdf = fetch_function(**fetch_kwargs)        # **fetch_kwargs unpacks the dictionary into keyword arguments.

    # Check that it returns a gdf 
    if not isinstance(fetched_gdf, gpd.GeoDataFrame):
        raise TypeError("Fetch function must return a GeoDataFrame.")


    # 2. Normalize source-specific data.
    normalized_gdf = normalize_function(fetched_gdf)

    if not isinstance(normalized_gdf, gpd.GeoDataFrame):
        raise TypeError("Normalize function must return a GeoDataFrame.")

    # 3. Prepare database-ready records.
    # # it returns a list[dict]
    prepared_records = prepare_source_records(
        gdf = normalized_gdf, 
        source_dataset = source_dataset, 
        country_code=country_code,
        source_id_column = "source_record_id",   # it will always be the same cause the 
    ) 

    # 4. Persist records through CRUD.
    if not prepared_records: # equivalent to if prepared_records == []:
        return 0


    # Performs DB persistance
    number_of_ingested_records = upsert_source_buildings(
        db = session,
        records = prepared_records
    )
    

    return number_of_ingested_records 

