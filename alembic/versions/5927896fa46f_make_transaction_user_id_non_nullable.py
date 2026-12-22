
"""create transactions table

Revision ID: 5927896fa46f
Revises: 77441d567021
"""

from alembic import op
import sqlalchemy as sa


revision = '5927896fa46f'
down_revision = '77441d567021'
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'transactions',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('amount', sa.Numeric(10, 2), nullable=False),
        sa.Column('type', sa.String(10), nullable=False),
        sa.Column('description', sa.String(255), nullable=True),
        sa.Column('transaction_date', sa.Date(), nullable=False),
        sa.Column('transaction_category', sa.String(50), nullable=True),
        sa.Column(
            'created_at',
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False
        ),
        sa.Column(
            'updated_at',
            sa.DateTime(),
            server_default=sa.func.now(),
            nullable=False
        ),
        sa.Column('user_id', sa.Integer(), nullable=True),
        sa.CheckConstraint(
            "type IN ('income', 'expense')",
            name='ck_transaction_type'
        ),
        sa.ForeignKeyConstraint(
            ['user_id'],
            ['users.id'],
            name='fk_transactions_user_id_users'
        )
    )


def downgrade() -> None:
    op.drop_table('transactions')
