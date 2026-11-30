"""add peach blossom stage tracking columns

Revision ID: add_peach_stage_cols
Revises: add_tarot_history
Create Date: 2026-04-13
"""
from alembic import op
import sqlalchemy as sa

revision = 'add_peach_stage_cols'
down_revision = 'add_tarot_history'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('peach_blossom_profiles', schema=None) as batch_op:
        batch_op.add_column(sa.Column('current_stage', sa.Integer(), nullable=False, server_default='0'))
        batch_op.add_column(sa.Column('stage_data', sa.JSON(), nullable=True))
        batch_op.add_column(sa.Column('coins_claimed', sa.JSON(), nullable=True))


def downgrade():
    with op.batch_alter_table('peach_blossom_profiles', schema=None) as batch_op:
        batch_op.drop_column('coins_claimed')
        batch_op.drop_column('stage_data')
        batch_op.drop_column('current_stage')
