from sqlalchemy.engine import Engine
from app.core.db.db import engine
from app.core.db.db import SessionLocal
from app.services.export import export_raw_osm_buildings

def main():
    db = SessionLocal()
    try:
        output = export_raw_osm_buildings(engine=engine)
        print(f"output {output} ")
    finally:
        db.close()

if __name__ == "__main__":
    main()