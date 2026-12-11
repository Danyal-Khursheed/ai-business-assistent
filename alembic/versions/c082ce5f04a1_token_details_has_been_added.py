"""token details has been added

Revision ID: c082ce5f04a1
Revises: c2063b4638c1
Create Date: 2026-12-11 16:54:55.880531

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'c082ce5f04a1'
down_revision: Union[str, Sequence[str], None] = 'c2063b4638c1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
