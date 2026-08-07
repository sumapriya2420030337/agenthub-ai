"""Capability Domain Model Module for AgentHub AI.

This module defines the SQLAlchemy 2.0 ORM `Capability` model representing specific
atomic capabilities (e.g., translation, ocr, speech_to_text, summarization)
advertised by AI service providers. Capabilities serve as the core registry index
queried by the AI Broker for dynamic provider discovery, filtering, and execution routing.
"""

from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.models import AuditMixin, Base, SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from .provider import Provider


class Capability(UUIDMixin, TimestampMixin, SoftDeleteMixin, AuditMixin, Base):
    """ORM model representing an advertised capability offered by an AI Provider.

    Attributes:
        provider_id (Mapped[str]): Foreign key linking capability to parent Provider entity.
        capability_name (Mapped[str]): Standardized capability identifier (e.g., 'translation', 'ocr').
        category (Mapped[str]): High-level domain category (e.g., 'Document', 'Vision', 'Language').
        description (Mapped[Optional[str]]): Detailed textual specification of capability features.
        input_types (Mapped[list[str]]): Supported input MIME or format types (e.g., ["pdf", "text"]).
        output_types (Mapped[list[str]]): Supported output MIME or format types (e.g., ["text", "json"]).
        supported_languages (Mapped[list[str]]): List of supported natural or programming languages.
        max_request_size_mb (Mapped[int]): Maximum payload size allowed for execution requests in MB.
        streaming_supported (Mapped[bool]): Flag indicating whether response streaming is supported.
        batch_supported (Mapped[bool]): Flag indicating whether batch execution is supported.
        price_modifier (Mapped[float]): Execution cost multiplier applied over provider base price.
        provider (Mapped[Provider]): Joined relationship back to the owning Provider.
    """

    __tablename__ = "capabilities"

    provider_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("providers.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    capability_name: Mapped[str] = mapped_column(
        String(100),
        index=True,
        nullable=False,
    )
    category: Mapped[str] = mapped_column(
        String(100),
        index=True,
        nullable=False,
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    input_types: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )
    output_types: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )
    supported_languages: Mapped[list[str]] = mapped_column(
        JSON,
        default=list,
        nullable=False,
    )
    max_request_size_mb: Mapped[int] = mapped_column(
        Integer,
        default=10,
        nullable=False,
    )
    streaming_supported: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    batch_supported: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )
    price_modifier: Mapped[float] = mapped_column(
        Float,
        default=1.0,
        nullable=False,
    )

    # Relationship back to parent Provider
    provider: Mapped["Provider"] = relationship(
        "Provider",
        back_populates="capabilities",
        lazy="joined",
    )

    @property
    def supports_streaming(self) -> bool:
        """Check if streaming execution is supported.

        Returns:
            bool: True if streaming is enabled, False otherwise.
        """
        return self.streaming_supported

    @property
    def supports_batch(self) -> bool:
        """Check if batch execution is supported.

        Returns:
            bool: True if batch processing is enabled, False otherwise.
        """
        return self.batch_supported

    def matches_requirements(
        self,
        required_capability: Optional[str] = None,
        required_input: Optional[str] = None,
        required_output: Optional[str] = None,
        required_language: Optional[str] = None,
    ) -> bool:
        """Evaluate whether this capability satisfies specified selection criteria.

        Designed for direct invocation by the AI Broker during dynamic capability discovery.
        All string comparisons are performed in a case-insensitive manner.

        Args:
            required_capability: Target capability identifier (e.g., 'translation').
            required_input: Required input format/type (e.g., 'pdf').
            required_output: Required output format/type (e.g., 'json').
            required_language: Required language specification (e.g., 'English').

        Returns:
            bool: True if all specified requirements match, False otherwise.
        """
        if required_capability and self.capability_name.lower() != required_capability.lower():
            return False

        if required_input and not any(
            inp.lower() == required_input.lower() for inp in (self.input_types or [])
        ):
            return False

        if required_output and not any(
            out.lower() == required_output.lower() for out in (self.output_types or [])
        ):
            return False

        if required_language and not any(
            lang.lower() == required_language.lower() for lang in (self.supported_languages or [])
        ):
            return False

        return True

    def to_dict(self) -> dict[str, Any]:
        """Convert the Capability model instance into a JSON-serializable dictionary.

        Excludes SQLAlchemy internal state attributes and formats complex types.

        Returns:
            dict[str, Any]: Dictionary containing all public capability fields.
        """
        return {
            "id": self.id,
            "provider_id": self.provider_id,
            "capability_name": self.capability_name,
            "category": self.category,
            "description": self.description,
            "input_types": self.input_types or [],
            "output_types": self.output_types or [],
            "supported_languages": self.supported_languages or [],
            "max_request_size_mb": self.max_request_size_mb,
            "streaming_supported": self.streaming_supported,
            "batch_supported": self.batch_supported,
            "supports_streaming": self.supports_streaming,
            "supports_batch": self.supports_batch,
            "price_modifier": self.price_modifier,
            "is_deleted": self.is_deleted,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": self.created_by,
            "updated_by": self.updated_by,
        }


__all__ = ["Capability"]