
"""make transaction user_id non-nullable

Revision ID: b3e9f2e12bae
Revises: 5927896fa46f
"""

from alembic import op
import sqlalchemy as sa


revision = 'b3e9f2e12bae'
down_revision = '5927896fa46f'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.alter_column(
        'transactions',
        'user_id',
        existing_type=sa.Integer(),
        nullable=False
    )


def downgrade() -> None:
    op.alter_column(
        'transactions',
        'user_id',
        existing_type=sa.Integer(),
        nullable=True
    )
