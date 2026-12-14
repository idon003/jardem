"""one offer per provider and one accepted offer per request

Revision ID: c7d3e5a1f482
Revises: b1f2a7c90d11
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "c7d3e5a1f482"
down_revision: Union[str, Sequence[str], None] = "b1f2a7c90d11"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_unique_constraint(
        "uq_offers_request_provider", "offers", ["request_id", "provider_id"]
    )
    op.create_index(
        "uq_offers_one_accepted_per_request",
        "offers",
        ["request_id"],
        unique=True,
        postgresql_where=sa.text("status = 'accepted'"),
    )


def downgrade() -> None:
    op.drop_index("uq_offers_one_accepted_per_request", table_name="offers")
    op.drop_constraint("uq_offers_request_provider", "offers", type_="unique")
