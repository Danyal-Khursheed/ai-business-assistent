"""token details has been addedee

Revision ID: 27d1427c89c9
Revises: c082ce5f04a1
Create Date: 2026-12-11 16:57:29.166030

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '27d1427c89c9'
down_revision: Union[str, Sequence[str], None] = 'c082ce5f04a1'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
