from app.core.db.db import Base
from app.models.building import Building, BuildingSourceRecord

print("Registered tables:")
print(Base.metadata.tables.keys())

print("\nBuilding columns:")
print(Building.__table__.columns.keys())

print("\nBuildingSourceRecord columns:")
print(BuildingSourceRecord.__table__.columns.keys())