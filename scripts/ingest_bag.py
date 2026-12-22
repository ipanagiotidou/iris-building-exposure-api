# Scenario A: You run ingestion from a standalone Python script.
# This script is responsible for starting the ingestion.
# These scripts would:
# - Create the session using SessionLocal().
# - Call the shared ingestion workflow.
# - Commit or roll back.
# - Close the session.
# That keeps your ingestion process independent of FastAPI and makes it easier to run manually or schedule later.

from app.core.db.db import SessionLocal
from app.workflows.ingest_source import ingest_source
from app.schemas.bounding_box import BoundingBox 

from app.sources.bag.adapter import BAGBuildingAdapter
from app.sources.bag.normalize import _normalize_bag_gdf


def main():

    # SQLAlchemy creates a session connected to your database engine.
    #  Later, pass this session to the workflow.
    
    db = SessionLocal()


    try:
        number_of_ingested_records = ingest_source(
            fetch_function = BAGBuildingAdapter().fetch_buildings, 
            normalize_function = _normalize_bag_gdf,
            source_dataset = 'BAG',
            country_code="NL",
            session = db,
            fetch_kwargs= {"bbox" : BoundingBox(

                west=6.847821109563105,
                south=53.32142306211949,
                east=6.849652432090925,
                north=53.322368242387824,

            )},
        )  

        # Commit the transaction
        db.commit()

        print(f"Successfully inserted {number_of_ingested_records} records.")

    except Exception:

        db.rollback()  # If something fails, rollback() cancels the uncommitted changes.
        raise

    finally:
        db.close()      # The session releases its database resources.



if __name__ == "__main__":
    main() 