"""add ink_coins to admin_users

Revision ID: add_ink_coins_admin
Revises: add_admin_models
Create Date: 2026-03-22

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_ink_coins_admin'
down_revision = '2b3c4d5e6f7g'
branch_labels = None
depends_on = None


def upgrade():
    # Add ink_coins column to admin_users table
    op.add_column('admin_users', sa.Column('ink_coins', sa.Integer(), nullable=False, server_default='0', comment='墨币余额'))


def downgrade():
    # Remove ink_coins column from admin_users table
    op.drop_column('admin_users', 'ink_coins')
