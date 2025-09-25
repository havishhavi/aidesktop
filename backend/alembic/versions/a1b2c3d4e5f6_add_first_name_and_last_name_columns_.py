"""Add first_name and last_name columns to users

Revision ID: a1b2c3d4e5f6
Revises: df9eaa268c01
Create Date: 2025-09-24 22:38:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'a1b2c3d4e5f6'
down_revision = 'df9eaa268c01'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add first_name and last_name columns
    op.add_column('users', sa.Column('first_name', sa.String(length=100), nullable=True))
    op.add_column('users', sa.Column('last_name', sa.String(length=100), nullable=True))
    
    # Remove the full_name column as it's now a computed property
    op.drop_column('users', 'full_name')


def downgrade() -> None:
    # Add back full_name column
    op.add_column('users', sa.Column('full_name', sa.String(length=200), nullable=True))
    
    # Remove first_name and last_name columns
    op.drop_column('users', 'last_name')
    op.drop_column('users', 'first_name')