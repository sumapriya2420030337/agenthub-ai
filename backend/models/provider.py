from sqlalchemy import Boolean
from sqlalchemy import Float
from sqlalchemy import Integer
from sqlalchemy import String

from sqlalchemy.orm import Mapped
from sqlalchemy.orm import mapped_column
from sqlalchemy.orm import relationship

from models.common import Base
from models.common import TimestampMixin
from models.common import UUIDMixin


class Provider(Base, UUIDMixin, TimestampMixin):

    __tablename__ = "providers"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
    )

    description: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    wallet: Mapped[str] = mapped_column(
        String(120),
        nullable=False,
        unique=True,
    )

    endpoint: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    provider_type: Mapped[str] = mapped_column(
        String(30),
        default="gemini",
    )

    price: Mapped[float] = mapped_column(
        Float,
        default=0.0,
    )

    latency: Mapped[int] = mapped_column(
        Integer,
        default=0,
    )

    trust_score: Mapped[int] = mapped_column(
        Integer,
        default=75,
    )

    available: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
    )

    capabilities = relationship(
        "Capability",
        back_populates="provider",
        cascade="all, delete",
    )

    feedbacks = relationship(
        "Feedback",
        back_populates="provider",
        cascade="all, delete",
    )

    transactions = relationship(
        "Transaction",
        back_populates="provider",
        cascade="all, delete",
    )