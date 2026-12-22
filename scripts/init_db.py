from sqlalchemy import text


from app.core.db.db import Base, engine

# DO NOT DELETE THESE IMPORTS EVEN IF THE CLASSES ARE NOT ACCESSED ...
# Import models to register their tables in Base.metadata
# REASON: "a model gets registered only when python IMPORTS THE FILE WHERE THE CLASS IS DEFINED"
from app.models.building_source import BuildingSourceRecord   # class BuildingSourceRecord(Base)
from app.models.building import Building                      # class Building(Base)


def main():

    # 1. Enable PostGIS (to recognize geometry column!)

    # engine.begin() is a SQLAlchemy context manager that:
    # - Opens a database connection.
    # - Starts a transaction.
    # - Executes your SQL command.
    # - Commits automatically if everything succeeds.
    # - Rolls back if an exception occurs.
    # - Closes the connection.

    with engine.begin() as connection:
        connection.execute(
            text("CREATE EXTENSION IF NOT EXISTS postgis;")
        )

        print("PostGIS extension enabled.")

        # 2. Drop all tables registered in SQLAlchemy metadata 
        Base.metadata.drop_all(bind=connection)


        # 3. Re-create all registered tables

        # IMPORTANT NOTE:
        #   - create_all() will only create tables from models that are already registered in Base.metadata that is imported from app.core.db.db 
        #   - Registered = "a model gets registered only when python IMPORTS THE FILE WHERE THE CLASS IS DEFINED" --> look above
        # SQLAlchemy creates the tables that don't already exist in PostgreSQL.

        # IMPROVEMENT: Later, we can introduce Alembic migrations so that changes to your database models are managed systematically rather than relying on create_all().
        Base.metadata.create_all(bind=engine)
    
    print("Tables recreated successfully.")


# this is the first to run at runtime 
if __name__ == "__main__":
    main()