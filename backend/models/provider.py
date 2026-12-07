from decimal import Decimal
import uuid
import datetime

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, String, func, Numeric
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from backend.database.base import Base


class Provider(Base):
    __tablename__ = "providers"
    __table_args__ = (
        CheckConstraint(
            "rating >= 0 AND rating <= 5", name="check_rating_range"
        ),
        CheckConstraint(
            "completed_requests >= 0", name="check_completed_requests_non_negative"
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    rating: Mapped[Decimal | None] = mapped_column(Numeric(3, 2), nullable=True)
    completed_requests: Mapped[int] = mapped_column(
        default=0, server_default="0", nullable=False
    )
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_verified: Mapped[bool] = mapped_column(
        default=False, server_default="false", nullable=False
    )
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    user: Mapped["User"] = relationship(back_populates="provider")
    offers: Mapped[list["Offer"]] = relationship(back_populates="provider")