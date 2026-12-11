"""token details has been add

Revision ID: a08e0f4a1c60
Revises: 27d1427c89c9
Create Date: 2026-12-11 17:45:52.001655

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a08e0f4a1c60'
down_revision: Union[str, Sequence[str], None] = '27d1427c89c9'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
