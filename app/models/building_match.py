from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    Boolean, 
    DateTime, 
    Float, 
    ForeignKey, 
    Integer, 
    String, 
    func,
    UniqueConstraint,
    CheckConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db.db import Base

if TYPE_CHECKING:
    from app.models.building_source_record import BuildingSourceRecord


class BuildingMatch(Base):
    __tablename__ = "building_matches"

    
    # What makes one raw record unique
    __table_args__ = (
        UniqueConstraint(
            "source_record_a_id", 
            "source_record_b_id", 
            name= "uq_building_match_pair"
        ),
        # Our matching code will always put the smaller database ID in source_record_a_id. This gives every pair one consistent representation.
        CheckConstraint(
            "source_record_a_id < source_record_b_id",
            name="ck_building_match_pair_order",
        ),
        CheckConstraint(
            "status IN ('candidate', 'confirmed', 'rejected', 'needs_review')",
            name="ck_building_match_status",
        ),
    )

    # DB identifier
    id: Mapped[int] = mapped_column(
        Integer, 
        primary_key=True
    )

    # Generic source record references
    source_record_a_id: Mapped[int] = mapped_column(
        ForeignKey("building_source_records.id"), 
        nullable=False, 
        index=True
    )

    source_record_b_id: Mapped[int] = mapped_column(
        ForeignKey("building_source_records.id"), 
        nullable=False, 
        index=True
    )

    
    # Spatial metrics
    intersection_area_m2: Mapped[float | None] = mapped_column(Float, nullable=True)    
    match_iou: Mapped[float | None] = mapped_column(Float, nullable=True)      # IoU (Intersection over Union) --> Overlap Quality

    # Spatial metrics: both coverage ratios. This allows us to calculate the percentage of each geometry covered by the intersection. 
    coverage_a_ratio: Mapped[float | None] = mapped_column(Float, nullable=True) 
    coverage_b_ratio: Mapped[float | None] = mapped_column(Float, nullable=True) 

    centroid_distance_m: Mapped[float | None] = mapped_column(Float, nullable=True)     # Proximity Quality 

    # Ranking from both perspectives
    rank_for_a: Mapped[int | None] = mapped_column(Integer)
    rank_for_b: Mapped[int | None] = mapped_column(Integer)

    # Matching information
    match_method: Mapped[str | None] = mapped_column(String(100), nullable=True)
    match_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)

    status: Mapped[str] = mapped_column(
        String(30),
        nullable = False, 
        default = "candidate",
    )


    # Timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    # RELATIONSHIPS (PYTHON - NAVIGATION) ---------------------------------------------------------------------------------------------------------

    source_record_a: Mapped["BuildingSourceRecord"] = relationship(
        "BuildingSourceRecord",
        foreign_keys=[source_record_a_id],
        back_populates="matches_as_a",
    )

    source_record_b: Mapped["BuildingSourceRecord"] = relationship(
        "BuildingSourceRecord",
        foreign_keys=[source_record_b_id],
        back_populates="matches_as_b",
    )

