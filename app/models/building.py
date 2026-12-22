from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean, 
    Float, 
    Integer, 
    String,  
    DateTime, 
    func, 
    ForeignKey, 
    UniqueConstraint 
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship  # orm = object-related mapping 
from geoalchemy2 import Geometry

from app.core.db.db import Base
# removed and replaced by the relationship
# from app.models.source_building import BuildingSourceRecord

if TYPE_CHECKING:
    from app.models.building_source import BuildingSourceRecord

""" 
EXPLAIN Mapped + mapped_column:

    - Altogether: “geom is a mapped attribute, stored in DB as a geometry COLUMN."

    - geom: Mapped[...] = mapped_column(...) 
    # Left side: COLUMN-MANAGED ATTRIBUTE
    # Right side: DATABASE COLUMN

    - LEFT SIDE: geom: Mapped[object]   --> Python typing / ORM hint.
            --> type hint for SQLAlchemy ORM (Python typing / ORM hint).
            --> This attribute is mapped to a database COLUMN.
            --> This is a COLUMN-MANAGED ATTRIBUTE, NOT JUST a normal Python attribute. 
    
    - RIGHT SIDE: mapped_column(Geometry(...))
            --> the actual database column definition.

"""

# Define the Data Model. 
# To do so, make a Python class that inherits from Base, which is the declarative base class provided by SQLAlchemy.
# The canonical building table should be STRICT. We want to enforce a consistent, clean, canonical schema.
# Each attribute of the class represents a column in the relevant database table.
# registered with SQLAlchemy's Base.metadata when the module is imported.

# Keep GLOBAL and source-independent. Add geographic context.
class Building(Base):
    # Name of table in the database.
    __tablename__ = "buildings"      # one row per canonical building, containing the selected/final attributes.


    # Identity
    id: Mapped[int] = mapped_column(
        Integer, 
        primary_key=True, 
        index=True,
    )  # when primary_key=True, SQLAlchemy automatically creates a unique index on that column.

    # where the real-world building is located
    # One caveat: country boundaries and datasets don't always align perfectly, so eventually you may need a more flexible geographic coverage model than a simple country code.
    country_code: Mapped[str] = mapped_column(
        String(2),
        nullable=False,
        index=True,
    )

    # CANONICAL Geometry
    geom: Mapped[object] = mapped_column(
        Geometry("MULTIPOLYGON", srid=4326), 
        nullable=False,
    )

    # Geometry attributes 
    footprint_area_m2: Mapped[float | None] = mapped_column(Float)
    floorspace_m2: Mapped[float | None] = mapped_column(Float)
    
    # Building attributes 
    building_type: Mapped[str | None] = mapped_column(String(100)) 
    construction_type: Mapped[str | None] = mapped_column(String(100))
    occupancy_type: Mapped[str | None] = mapped_column(String(100))
    num_storeys: Mapped[int | None] = mapped_column(Integer)
    height_m: Mapped[float | None] = mapped_column(Float,)
    roof_shape: Mapped[str | None] = mapped_column(String(100))
    year_built: Mapped[int | None] = mapped_column(Integer)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now(), 
        nullable=False
    )


    # Optional canonical-level attributes: full source tags snapshot as JSON  
    tags_json: Mapped[dict | None] = mapped_column(
        JSONB, 
        nullable=True
    )

    # Information
    notes: Mapped[str | None] = mapped_column(String(1000))


    # RELATIONSHIPS -------------------------------------------------------------------------------------------------------------------------------

    # RELATIONSHIPS - it's not a DB column. A Convenient Python Navigation.
    # The relationship doesn't create an additional database column. The actual database link is established by building_id and its ForeignKey.
    # relationship attribute that ALLOWS you to ACCESS the RELATED BuildingSourceRecord objects associated with a Building object.
    # The relationship() definitions add the convenient Python-level navigation. 
    # For example: building.source_records --> returns all source records belonging to that building.
    # Why cascade="all, delete-orphan"?
    #       -- If a canonical building is deleted, its associated source records are deleted too. 
    #       -- This is appropriate if source records cannot exist independently of a canonical building.
    # REVERSE RELATIONSHIP ... EXISTS IN building class 
    # Bidirectional SQLAlchemy relationship without circular runtime imports. Both models can now reference each other without importing each other at runtime.
    
    # REMOVE cascade="all, delete-orphan" cause it would delete source records when they are removed from the canonical building relationship.
    source_records: Mapped[list["BuildingSourceRecord"]] = relationship(
        "BuildingSourceRecord",
        back_populates="building",
    )


    def __repr__(self) -> str:
        return f"Building(id={self.id!r})"
    

