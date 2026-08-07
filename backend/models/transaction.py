"""Transaction Domain Model Module for AgentHub AI.

This module defines the SQLAlchemy 2.0 ORM `Transaction` model, representing
an execution ledger for service invocations across the capability registry.
It tracks request/response payloads, execution telemetry, cost, and historical trust
snapshots, while providing schema-ready optional attributes for future Web3/Algorand
settlement layer integration.
"""

from decimal import Decimal
from typing import TYPE_CHECKING, Any, Optional
import uuid

from sqlalchemy import JSON, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from database.models import AuditMixin, Base, SoftDeleteMixin, TimestampMixin, UUIDMixin

if TYPE_CHECKING:
    from .provider import Provider


def _generate_request_id() -> str:
    """Generate a canonical UUIDv4 string for request tracing.

    Returns:
        str: Hexadecimal hyphenated string representation of a request ID.
    """
    return str(uuid.uuid4())


class Transaction(UUIDMixin, TimestampMixin, SoftDeleteMixin, AuditMixin, Base):
    """ORM model representing an execution ledger entry for a service invocation.

    Attributes:
        provider_id (Mapped[str]): Foreign Key linking execution record to Provider entity.
        request_id (Mapped[str]): Unique request correlation ID for end-to-end telemetry.
        service_name (Mapped[str]): Target service or capability invoked during request.
        request_payload (Mapped[dict[str, Any]]): Original execution request parameters/body.
        response_payload (Mapped[dict[str, Any]]): Resulting response payload or output.
        execution_time_ms (Mapped[int]): Measured end-to-end execution latency in milliseconds.
        status (Mapped[str]): Execution status (SUCCESS, FAILED, TIMEOUT, CANCELLED, PENDING).
        error_message (Mapped[Optional[str]]): Textual error diagnostic if execution failed.
        price (Mapped[Decimal]): Calculated monetary cost for the invocation.
        currency (Mapped[str]): Ticker symbol for monetary calculation (default: ALGO).
        trust_score_snapshot (Mapped[float]): Provider trust rating captured at execution time.
        transaction_hash (Mapped[Optional[str]]): Blockchain transaction identifier for Web3 settlement.
        block_number (Mapped[Optional[int]]): Ledger block height where settlement occurred.
        payment_status (Mapped[Optional[str]]): On-chain payment status (e.g., PENDING, PAID, REFUNDED).
        smart_contract_id (Mapped[Optional[str]]): Algorand application ID or contract address.
        wallet_address (Mapped[Optional[str]]): Payer or escrow public wallet address.
        provider (Mapped[Provider]): Joined relationship back to target Provider.
    """

    __tablename__ = "transactions"

    provider_id: Mapped[str] = mapped_column(
        String(36),
        ForeignKey("providers.id", ondelete="CASCADE"),
        index=True,
        nullable=False,
    )
    request_id: Mapped[str] = mapped_column(
        String(100),
        default=_generate_request_id,
        unique=True,
        index=True,
        nullable=False,
    )
    service_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    request_payload: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        default=dict,
        nullable=False,
    )
    response_payload: Mapped[dict[str, Any]] = mapped_column(
        JSON,
        default=dict,
        nullable=False,
    )
    execution_time_ms: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )
    status: Mapped[str] = mapped_column(
        String(30),
        default="SUCCESS",
        index=True,
        nullable=False,
    )
    error_message: Mapped[Optional[str]] = mapped_column(
        Text,
        nullable=True,
    )
    price: Mapped[Decimal] = mapped_column(
        Numeric(10, 4),
        default=Decimal("0.0000"),
        nullable=False,
    )
    currency: Mapped[str] = mapped_column(
        String(10),
        default="ALGO",
        nullable=False,
    )
    trust_score_snapshot: Mapped[float] = mapped_column(
        Numeric(5, 2),
        default=75.0,
        nullable=False,
    )

    # Web3 / Blockchain Optional Settlement Fields
    transaction_hash: Mapped[Optional[str]] = mapped_column(
        String(100),
        index=True,
        nullable=True,
    )
    block_number: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
    )
    payment_status: Mapped[Optional[str]] = mapped_column(
        String(30),
        index=True,
        nullable=True,
    )
    smart_contract_id: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
    )
    wallet_address: Mapped[Optional[str]] = mapped_column(
        String(100),
        nullable=True,
    )

    # Relationship back to target Provider
    provider: Mapped["Provider"] = relationship(
        "Provider",
        back_populates="transactions",
        lazy="joined",
    )

    @property
    def is_success(self) -> bool:
        """Check if invocation executed successfully.

        Returns:
            bool: True if status is 'SUCCESS', False otherwise.
        """
        return self.status == "SUCCESS"

    @property
    def is_paid(self) -> bool:
        """Check if on-chain or off-chain payment settlement is confirmed.

        Returns:
            bool: True if payment_status is 'PAID', False otherwise.
        """
        return self.payment_status == "PAID"

    def mark_success(
        self,
        response_payload: Optional[dict[str, Any]] = None,
        execution_time_ms: Optional[int] = None,
    ) -> None:
        """Update transaction state to successful execution without committing session.

        Args:
            response_payload: Optional JSON output payload from provider execution.
            execution_time_ms: Optional latency measurement in milliseconds.
        """
        self.status = "SUCCESS"
        self.error_message = None
        if response_payload is not None:
            self.response_payload = response_payload
        if execution_time_ms is not None:
            self.execution_time_ms = execution_time_ms

    def mark_failed(
        self,
        error_message: str,
        response_payload: Optional[dict[str, Any]] = None,
        execution_time_ms: Optional[int] = None,
    ) -> None:
        """Update transaction state to failed execution without committing session.

        Args:
            error_message: Diagnostic explanation of execution failure.
            response_payload: Optional error response object from provider.
            execution_time_ms: Optional latency measurement up to failure point.
        """
        self.status = "FAILED"
        self.error_message = error_message
        if response_payload is not None:
            self.response_payload = response_payload
        if execution_time_ms is not None:
            self.execution_time_ms = execution_time_ms

    def mark_paid(
        self,
        transaction_hash: str,
        block_number: Optional[int] = None,
        smart_contract_id: Optional[str] = None,
        wallet_address: Optional[str] = None,
    ) -> None:
        """Update transaction payment settlement fields without committing session.

        Args:
            transaction_hash: On-chain settlement transaction hash identifier.
            block_number: Optional block number where transaction was minted.
            smart_contract_id: Optional Algorand application ID or contract string.
            wallet_address: Optional payer or escrow wallet address.
        """
        self.payment_status = "PAID"
        self.transaction_hash = transaction_hash
        if block_number is not None:
            self.block_number = block_number
        if smart_contract_id is not None:
            self.smart_contract_id = smart_contract_id
        if wallet_address is not None:
            self.wallet_address = wallet_address

    def to_dict(self) -> dict[str, Any]:
        """Convert the Transaction model instance into a JSON-serializable dictionary.

        Excludes SQLAlchemy internal state attributes and formats complex types.

        Returns:
            dict[str, Any]: Dictionary containing all public transaction attributes.
        """
        return {
            "id": self.id,
            "provider_id": self.provider_id,
            "request_id": self.request_id,
            "service_name": self.service_name,
            "request_payload": self.request_payload or {},
            "response_payload": self.response_payload or {},
            "execution_time_ms": self.execution_time_ms,
            "status": self.status,
            "error_message": self.error_message,
            "price": float(self.price) if self.price is not None else 0.0,
            "currency": self.currency,
            "trust_score_snapshot": (
                float(self.trust_score_snapshot)
                if self.trust_score_snapshot is not None
                else 75.0
            ),
            "transaction_hash": self.transaction_hash,
            "block_number": self.block_number,
            "payment_status": self.payment_status,
            "smart_contract_id": self.smart_contract_id,
            "wallet_address": self.wallet_address,
            "is_success": self.is_success,
            "is_paid": self.is_paid,
            "is_deleted": self.is_deleted,
            "deleted_at": self.deleted_at.isoformat() if self.deleted_at else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "created_by": self.created_by,
            "updated_by": self.updated_by,
        }


__all__ = ["Transaction"]