"""add user role

Revision ID: 5a814ee722fd
Revises: 7ee271a02d4d
Create Date: 2026-12-07 12:32:18.739864

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '5a814ee722fd'
down_revision: Union[str, Sequence[str], None] = '7ee271a02d4d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

user_role_enum = postgresql.ENUM(
    'admin',
    'project_manager',
    'member',
    name='user_role',
)


def upgrade() -> None:
    """Upgrade schema."""
    user_role_enum.create(op.get_bind(), checkfirst=True)
    op.add_column(
        'users',
        sa.Column(
            'role',
            user_role_enum,
            server_default='member',
            nullable=False,
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column('users', 'role')
    user_role_enum.drop(op.get_bind(), checkfirst=True)