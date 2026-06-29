"""Study materials and practice session models."""

import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.system import Base, TimestampMixin, UUIDMixin


class StudyMaterial(UUIDMixin, TimestampMixin, Base):
    """Generated study material for a skill."""

    __tablename__ = "study_materials"

    skill_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roadmap_skills.id", ondelete="CASCADE"),
        nullable=False,
    )
    content_markdown: Mapped[str] = mapped_column(Text, nullable=False)
    diagrams_json: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON, nullable=True)
    generated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    skill: Mapped["RoadmapSkill"] = relationship(
        "RoadmapSkill", back_populates="study_materials"
    )


class PracticeSession(UUIDMixin, TimestampMixin, Base):
    """Practice session for a skill."""

    __tablename__ = "practice_sessions"

    skill_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roadmap_skills.id", ondelete="CASCADE"),
        nullable=False,
    )
    session_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # flashcard, quiz, reflection, coding
    content_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)

    skill: Mapped["RoadmapSkill"] = relationship(
        "RoadmapSkill", back_populates="practice_sessions"
    )


class Flashcard(UUIDMixin, Base):
    """Spaced repetition flashcards."""

    __tablename__ = "flashcards"

    skill_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("roadmap_skills.id", ondelete="CASCADE"),
        nullable=False,
    )
    question: Mapped[str] = mapped_column(Text, nullable=False)
    answer: Mapped[str] = mapped_column(Text, nullable=False)
    difficulty: Mapped[str] = mapped_column(
        String(20), default="medium", nullable=False
    )
    next_review: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
    interval: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    repetition_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    skill: Mapped["RoadmapSkill"] = relationship(
        "RoadmapSkill", back_populates="flashcards"
    )
