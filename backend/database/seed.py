"""Provider Domain Model Module for AgentHub AI.

This module defines the SQLAlchemy 2.0 ORM `Provider` model representing AI
service providers within the capability registry. It includes attributes for
service metadata, pricing, blockchain wallet addressing, performance metrics,
and relationships to capabilities, user feedback, and economic transactions.
"""

from decimal import Decimal
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import Boolean, Float, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.models import AuditMixin, Base, SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from .capability import Capability
    from .feedback import Feedback
    from .transaction import Transaction


class Provider(UUIDMixin, TimestampMixin, SoftDeleteMixin, AuditMixin, Base):
    """ORM model representing an AI Service Provider in AgentHub AI.

    Attributes:
        name (Mapped[str]): Unique human-readable identifier for the provider.
        description (Mapped[Optional[str]]): Detailed textual summary of provider capabilities.
        provider_type (Mapped[str]): Category of execution engine (e.g., gemini, groq, openai, local, custom).
        endpoint (Mapped[str]): Unique operational API endpoint URL for service routing.
        wallet_address (Mapped[Optional[str]]): Algorand or Web3 public wallet address for settlement.
        price (Mapped[Decimal]): Unit execution price for provider invocations.
        currency (Mapped[str]): Ticker symbol for pricing settlement (default: ALGO).
        latency_ms (Mapped[Optional[int]]): Average recorded response latency in milliseconds.
        availability (Mapped[bool]): Operational state flag indicating active availability.
        version (Mapped[str]): Semantic version string of the published provider interface.
        trust_score (Mapped[float]): Dynamic calculated trust rating (0 to 100).
        total_requests (Mapped[int]): Cumulative volume of processed service requests.
        successful_requests (Mapped[int]): Cumulative volume of successfully executed requests.
        average_rating (Mapped[float]): Average user feedback score (1.0 to 5.0).
        capabilities (Mapped[list[Capability]]): Collection of published capability declarations.
        feedbacks (Mapped[list[Feedback]]): User ratings and feedback records.
        transactions (Mapped[list[Transaction]]): Financial and execution transaction logs.
    """

    __tablename__ = "providers"

    name: Mapped[str] = mapped_column(
        String(100),
        unique=True,
        index=True,
        nullable=False,
    )
    description: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    provider_type: Mapped[str] = mapped_column(
        String(50),
        index=True,
        nullable=False,
    )
    endpoint: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
    )
    wallet_address: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
    )
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 4),
        default=Decimal("0.0000"),
        index=True,
        nullable=False,
    )
    currency: Mapped[str] = mapped_column(
        String(10),
        default="ALGO",
        nullable=False,
    )
    latency_ms: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
    )
    availability: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        index=True,
        nullable=False,
    )
    version: Mapped[str] = mapped_column(
        String(20),
        default="1.0",
        nullable=False,
    )
    trust_score: Mapped[float] = mapped_column(
        Float,
        default=75.0,
        index=True,
        nullable=False,
    )
    total_requests: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    successful_requests: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    average_rating: Mapped[float] = mapped_column(
        Float,
        default=5.0,
        nullable=False,
    )

    # Relationships
    capabilities: Mapped[list["Capability"]] = relationship(
        "Capability",
        back_populates="provider",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    feedbacks: Mapped[list["Feedback"]] = relationship(
        "Feedback",
        back_populates="provider",
        cascade="all, delete-orphan",
        lazy="selectin",
    )
    transactions: Mapped[list["Transaction"]] = relationship(
        "Transaction",
        back_populates="provider",
        cascade="all, delete-orphan",
        lazy="selectin",
    )

    @property
    def success_rate(self) -> float:
        """Calculate the proportion of successful requests to total requests.

        Returns:
            float: A float value between 0.0 and 1.0 representing execution success rate.
        """
        if self.total_requests <= 0:
            return 0.0
        return self.successful_requests / self.total_requests

    @property
    def status(self) -> str:
        """Return the operational status string based on provider availability.

        Returns:
            str: "ONLINE" if availability is True, otherwise "OFFLINE".
        """
        return "ONLINE" if self.availability else "OFFLINE"

    def to_dict(self) -> dict[str, Any]:
        """Convert the Provider model instance into a JSON-serializable dictionary.

        Excludes SQLAlchemy internal state attributes and formats complex types.

        Returns:
            dict[str, Any]: Dictionary containing all public entity attributes and computed properties.
        """
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "provider_type": self.provider_type,
            "endpoint": self.endpoint,
            "wallet_address": self.wallet_address,
            "price": float(self.price) if self.price is not None else 0.0,
            "currency": self.currency,
            "latency_ms": self.latency_ms,
            "availability": self.availability,
            "version": self.version,
            "trust_score": self.trust_score,
            "total_requests": self.total_requests,
            "successful_requests": self.successful_requests,
            "average_rating": self.average_rating,
            "success_rate": self.success_rate,
            "status": self.status,
            "is_deleted": self.is_deleted,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": self.created_by,
            "updated_by": self.updated_by,
        }


__all__ = ["Provider"]