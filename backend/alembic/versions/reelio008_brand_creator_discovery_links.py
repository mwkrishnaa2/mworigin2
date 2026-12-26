"""add Reelio brand creator discovery and canonical reel links

Revision ID: reelio008
Revises: brandcreator007
Create Date: 2026-12-26
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "reelio008"
down_revision: Union[str, None] = "brandcreator007"
branch_labels: Union[str, Sequence[str]] = None
depends_on: Union[str, Sequence[str]] = None


def upgrade() -> None:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    def columns(table: str) -> set[str]:
        return {item["name"] for item in inspector.get_columns(table)}

    brand_columns = columns("brand_accounts")
    with op.batch_alter_table("brand_accounts", recreate="never") as batch_op:
        if "secondary_categories" not in brand_columns:
            batch_op.add_column(sa.Column("secondary_categories", sa.JSON(), nullable=False, server_default=sa.text("'[]'")))
        if "service_areas" not in brand_columns:
            batch_op.add_column(sa.Column("service_areas", sa.JSON(), nullable=False, server_default=sa.text("'[]'")))

    creator_columns = columns("creator_profiles")
    with op.batch_alter_table("creator_profiles", recreate="never") as batch_op:
        if "secondary_categories" not in creator_columns:
            batch_op.add_column(sa.Column("secondary_categories", sa.JSON(), nullable=False, server_default=sa.text("'[]'")))

    campaign_columns = columns("brand_campaigns")
    with op.batch_alter_table("brand_campaigns", recreate="never") as batch_op:
        if "target_service_areas" not in campaign_columns:
            batch_op.add_column(sa.Column("target_service_areas", sa.JSON(), nullable=False, server_default=sa.text("'[]'")))
        if "compensation_type" not in campaign_columns:
            batch_op.add_column(sa.Column("compensation_type", sa.String(length=20), nullable=False, server_default=sa.text("'paid'")))
        if "application_deadline" not in campaign_columns:
            batch_op.add_column(sa.Column("application_deadline", sa.DateTime(timezone=True)))
        if "terms_and_conditions" not in campaign_columns:
            batch_op.add_column(sa.Column("terms_and_conditions", sa.Text(), nullable=False, server_default=sa.text("''")))

    post_columns = columns("creator_posts")
    with op.batch_alter_table("creator_posts", recreate="never") as batch_op:
        if "brand_id" not in post_columns:
            batch_op.add_column(sa.Column("brand_id", sa.String(length=36)))
        if "seller_id" not in post_columns:
            batch_op.add_column(sa.Column("seller_id", sa.String(length=36)))
        if "product_id" not in post_columns:
            batch_op.add_column(sa.Column("product_id", sa.String(length=36)))
        if "campaign_id" not in post_columns:
            batch_op.add_column(sa.Column("campaign_id", sa.String(length=36)))
        if "hashtags" not in post_columns:
            batch_op.add_column(sa.Column("hashtags", sa.JSON(), nullable=False, server_default=sa.text("'[]'")))

    indexes = {item["name"] for item in inspector.get_indexes("creator_posts")}
    if "ix_creator_posts_brand_id" not in indexes:
        op.create_index("ix_creator_posts_brand_id", "creator_posts", ["brand_id"])
    if "ix_creator_posts_seller_id" not in indexes:
        op.create_index("ix_creator_posts_seller_id", "creator_posts", ["seller_id"])
    if "ix_creator_posts_product_id" not in indexes:
        op.create_index("ix_creator_posts_product_id", "creator_posts", ["product_id"])
    if "ix_creator_posts_campaign_id" not in indexes:
        op.create_index("ix_creator_posts_campaign_id", "creator_posts", ["campaign_id"])


def downgrade() -> None:
    op.drop_index("ix_creator_posts_campaign_id", table_name="creator_posts")
    op.drop_index("ix_creator_posts_product_id", table_name="creator_posts")
    op.drop_index("ix_creator_posts_seller_id", table_name="creator_posts")
    op.drop_index("ix_creator_posts_brand_id", table_name="creator_posts")
    with op.batch_alter_table("creator_posts") as batch_op:
        batch_op.drop_column("hashtags")
        batch_op.drop_column("campaign_id")
        batch_op.drop_column("product_id")
        batch_op.drop_column("seller_id")
        batch_op.drop_column("brand_id")
    with op.batch_alter_table("brand_campaigns") as batch_op:
        batch_op.drop_column("terms_and_conditions")
        batch_op.drop_column("application_deadline")
        batch_op.drop_column("compensation_type")
        batch_op.drop_column("target_service_areas")
    with op.batch_alter_table("creator_profiles") as batch_op:
        batch_op.drop_column("secondary_categories")
    with op.batch_alter_table("brand_accounts") as batch_op:
        batch_op.drop_column("service_areas")
        batch_op.drop_column("secondary_categories")
