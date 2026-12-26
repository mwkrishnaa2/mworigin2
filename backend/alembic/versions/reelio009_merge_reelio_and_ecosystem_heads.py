"""merge Reelio additions with the existing ecosystem migration head

Revision ID: reelio009
Revises: 667daf571701, reelio008
Create Date: 2026-12-26
"""
from typing import Sequence, Union


revision: str = "reelio009"
down_revision: Union[str, tuple[str, ...]] = ("667daf571701", "reelio008")
branch_labels: Union[str, Sequence[str]] = None
depends_on: Union[str, Sequence[str]] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
