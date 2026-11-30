"""add tarot_history table

Revision ID: add_tarot_history
"""
from alembic import op
import sqlalchemy as sa

revision = 'add_tarot_history'
down_revision = 'add_ink_coins_admin'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'tarot_history',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('user_id', sa.Integer(), sa.ForeignKey('users.id'), nullable=False),
        sa.Column('mode', sa.String(32), nullable=False),
        sa.Column('question', sa.Text(), nullable=True),
        sa.Column('spread_type', sa.String(32), nullable=True),
        sa.Column('cards', sa.JSON(), nullable=False),
        sa.Column('interpretation', sa.Text(), nullable=True),
        sa.Column('verdict', sa.String(16), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_tarot_history_user_id', 'tarot_history', ['user_id'])


def downgrade():
    op.drop_index('ix_tarot_history_user_id', 'tarot_history')
    op.drop_table('tarot_history')
