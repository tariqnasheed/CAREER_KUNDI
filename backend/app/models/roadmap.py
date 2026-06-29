"""Career roadmap models."""

import uuid
from datetime import datetime
from typing import Any, Dict, List, Optional

from sqlalchemy import JSON, Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.system import Base, TimestampMixin, UUIDMixin


class Roadmap(UUIDMixin, TimestampMixin, Base):
    """User's career roadmap."""

    __tablename__ = "roadmaps"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    target_role: Mapped[str] = mapped_column(String(255), nullable=False)
    current_level: Mapped[str] = mapped_column(
        String(50), default="beginner", nullable=False
    )
    time_horizon: Mapped[str] = mapped_column(
        String(50), default="1 year", nullable=False
    )
    generated_data: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    status: Mapped[str] = mapped_column(
        String(50), default="active", nullable=False
    )

    user: Mapped["User"] = relationship("User", back_populates="roadmaps")
    phases: Mapped[List["RoadmapPhase"]] = relationship(
        "RoadmapPhase",
        back_populates="roadmap",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="RoadmapPhase.phase_order",
    )
    skills: Mapped[List["RoadmapSkill"]] = relationship(
        "RoadmapSkill",
        back_populates="roadmap",
        cascade="all, delete-orphan",
        lazy="selectin",
    )


class RoadmapPhase(UUIDMixin, Base):
    """Phases within a career roadmap."""

    __tablename__ = "roadmap_phases"

    roadmap_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roadmaps.id", ondelete="CASCADE"),
        nullable=False,
    )
    phase_name: Mapped[str] = mapped_column(String(255), nullable=False)
    phase_order: Mapped[int] = mapped_column(Integer, nullable=False)
    duration_weeks: Mapped[int] = mapped_column(Integer, nullable=False, default=4)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    roadmap: Mapped["Roadmap"] = relationship("Roadmap", back_populates="phases")
    skills: Mapped[List["RoadmapSkill"]] = relationship(
        "RoadmapSkill",
        back_populates="phase",
        lazy="selectin",
    )


class RoadmapSkill(UUIDMixin, Base):
    """Skills within a roadmap phase."""

    __tablename__ = "roadmap_skills"

    roadmap_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roadmaps.id", ondelete="CASCADE"),
        nullable=False,
    )
    phase_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roadmap_phases.id", ondelete="SET NULL"),
        nullable=True,
    )
    skill_name: Mapped[str] = mapped_column(String(255), nullable=False)
    proficiency_target: Mapped[str] = mapped_column(
        String(100), default="intermediate", nullable=False
    )
    resources: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(
        JSON, default=list, nullable=True
    )
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    roadmap: Mapped["Roadmap"] = relationship("Roadmap", back_populates="skills")
    phase: Mapped[Optional["RoadmapPhase"]] = relationship(
        "RoadmapPhase", back_populates="skills"
    )
    study_materials: Mapped[List["StudyMaterial"]] = relationship(
        "StudyMaterial",
        back_populates="skill",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    practice_sessions: Mapped[List["PracticeSession"]] = relationship(
        "PracticeSession",
        back_populates="skill",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    flashcards: Mapped[List["Flashcard"]] = relationship(
        "Flashcard",
        back_populates="skill",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
