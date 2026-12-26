"""add Reelio public discovery indexes

Revision ID: reelio010
Revises: reelio009
Create Date: 2026-12-26
"""
from typing import Sequence, Union

from alembic import op


revision: str = "reelio010"
down_revision: Union[str, None] = "reelio009"
branch_labels: Union[str, Sequence[str]] = None
depends_on: Union[str, Sequence[str]] = None


def upgrade() -> None:
    op.create_index(
        "ix_creator_posts_public_discovery",
        "creator_posts",
        ["status", "visibility", "content_type", "created_at"],
    )
    op.create_index(
        "ix_brand_accounts_public_discovery",
        "brand_accounts",
        ["status", "verification_status", "category"],
    )
    op.create_index(
        "ix_brand_campaigns_public_discovery",
        "brand_campaigns",
        ["status", "target_category", "target_city", "starts_at", "ends_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_brand_campaigns_public_discovery", table_name="brand_campaigns")
    op.drop_index("ix_brand_accounts_public_discovery", table_name="brand_accounts")
    op.drop_index("ix_creator_posts_public_discovery", table_name="creator_posts")
