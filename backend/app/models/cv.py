"""CV builder models."""

import uuid
from datetime import datetime
from typing import Any, Dict, Optional

from sqlalchemy import JSON, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.system import Base, TimestampMixin, UUIDMixin


class CVTemplate(UUIDMixin, Base):
    """CV/Resume template definitions."""

    __tablename__ = "cv_templates"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    html_structure: Mapped[str] = mapped_column(Text, nullable=False)
    css_styles: Mapped[str] = mapped_column(Text, nullable=False)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )

    documents: Mapped[list["CVDocument"]] = relationship(
        "CVDocument", back_populates="template", lazy="selectin"
    )


class CVDocument(UUIDMixin, TimestampMixin, Base):
    """User's CV document."""

    __tablename__ = "cv_documents"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
    )
    template_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cv_templates.id", ondelete="SET NULL"),
        nullable=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content_json: Mapped[Dict[str, Any]] = mapped_column(JSON, default=dict, nullable=False)
    content_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    user: Mapped["User"] = relationship("User", back_populates="cv_documents")
    template: Mapped[Optional["CVTemplate"]] = relationship(
        "CVTemplate", back_populates="documents"
    )
    sections: Mapped[list["CVSection"]] = relationship(
        "CVSection",
        back_populates="cv_document",
        cascade="all, delete-orphan",
        lazy="selectin",
        order_by="CVSection.order_index",
    )


class CVSection(UUIDMixin, Base):
    """Individual sections within a CV."""

    __tablename__ = "cv_sections"

    cv_document_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("cv_documents.id", ondelete="CASCADE"),
        nullable=False,
    )
    section_type: Mapped[str] = mapped_column(String(100), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_visible: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    cv_document: Mapped["CVDocument"] = relationship("CVDocument", back_populates="sections")
