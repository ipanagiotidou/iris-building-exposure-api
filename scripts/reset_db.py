
# THIS SCRIPT IS FOR *** DEVELOPMENT ***

from sqlalchemy import text

from app.core.db.db import Base, engine

# Import models to register their tables in Base.metadata
# DO NOT DELETE THESE IMPORTS EVEN IF THE CLASSES ARE NOT ACCESSED ...
# Import models to register their tables in Base.metadata
# REASON: "a model gets registered only when python IMPORTS THE FILE WHERE THE CLASS IS DEFINED"
from app.models.building_source import BuildingSourceRecord   # class BuildingSourceRecord(Base)
from app.models.building import Building                      # class Building(Base)
from app.models.building_match import BuildingMatch

def main():
    
    print("WARNING: This will DELETE all registered tables and their data.")

    confirmation = input(
        "Are you sure you want to reset the database? Type 'RESET': "
    )
    if confirmation != "RESET":
        print("Database reset cancelled.")
        return


    # engine.begin() is a SQLAlchemy context manager that:
    # - Opens a database connection.
    # - Starts a transaction.
    # - Executes your SQL command.
    # - Commits automatically if everything succeeds.
    # - Rolls back if an exception occurs.
    # - Closes the connection.

    with engine.begin() as connection:

        # 1. Enable PostGIS (to recognize geometry column!)
        connection.execute(
            text("CREATE EXTENSION IF NOT EXISTS postgis;")
        )
        print("PostGIS extension enabled.")


        # 2. Check db and schema  
        result = connection.execute(
            text("SELECT current_database(), current_schema()"
            )
        )
        print("current database & schema:", result.fetchone())

        # 3. Check registered models
        print("Registered tables:")
        print(Base.metadata.tables.keys())


        # 4. Drop all tables registered in SQLAlchemy metadata, respecting foreign-key dependencies. 
        Base.metadata.drop_all(bind=connection)
        print("Existing tables dropped.")


        # 5. Recreate all registered tables using THE SAME CONNECTION

        # IMPORTANT NOTE:
        #   - create_all() will only create tables from models that are already registered in Base.metadata that is imported from app.core.db.db 
        #   - Registered = "a model gets registered only when python IMPORTS THE FILE WHERE THE CLASS IS DEFINED" --> look above
        # SQLAlchemy creates the tables that don't already exist in PostgreSQL.

        # SQLAlchemy only creates tables for models that have been imported and registered with Base.
        # IMPROVEMENT: Later, we can introduce Alembic migrations so that changes to your database models are managed systematically rather than relying on create_all().
        Base.metadata.create_all(bind=connection)      # I'd keep the whole operation on the same connection. Use the same connection for dropping and recreating the tables:
        print("Tables recreated successfully.")

    print("Database reset completed successfully.")


# this is the first to run at runtime 
if __name__ == "__main__":
    main()