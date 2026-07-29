"""kullanicilar + telemetri tabloları, konusmalar.kullanici_id, turlar.kaynaklar

C (JWT auth) ve D (telemetri) commit'lerinde models.py değişti ama revizyon yazılmadı.
Bu revizyon şemayı models.py ile hizalar.

Revision ID: a3f2c19d4e77
Revises: f71c8d76ba83
Create Date: 2026-07-29

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'a3f2c19d4e77'
down_revision: Union[str, None] = 'f71c8d76ba83'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'kullanicilar',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('eposta', sa.String(length=255), nullable=False),
        sa.Column('sifre_hash', sa.String(length=255), nullable=False),
        sa.Column('ad', sa.String(length=100), nullable=True),
        sa.Column('olusturuldu', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )
    # models.py'de eposta unique=True + index=True → SQLAlchemy tek bir UNIQUE INDEX üretir
    op.create_index(op.f('ix_kullanicilar_eposta'), 'kullanicilar', ['eposta'], unique=True)

    op.create_table(
        'telemetri',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('soru', sa.String(), nullable=False),
        sa.Column('zenginlestirilmis_soru', sa.String(), nullable=True),
        sa.Column('kaynak_sayisi', sa.Integer(), nullable=False),
        sa.Column('sure_ms', sa.Integer(), nullable=False),
        sa.Column('olusturuldu', sa.DateTime(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
    )

    op.add_column('konusmalar', sa.Column('kullanici_id', sa.Integer(), nullable=True))
    op.create_foreign_key(
        'fk_konusmalar_kullanici_id',
        'konusmalar', 'kullanicilar',
        ['kullanici_id'], ['id'],
        ondelete='SET NULL',
    )

    op.add_column('turlar', sa.Column('kaynaklar', sa.JSON(), nullable=True))


def downgrade() -> None:
    op.drop_column('turlar', 'kaynaklar')
    op.drop_constraint('fk_konusmalar_kullanici_id', 'konusmalar', type_='foreignkey')
    op.drop_column('konusmalar', 'kullanici_id')
    op.drop_table('telemetri')
    op.drop_index(op.f('ix_kullanicilar_eposta'), table_name='kullanicilar')
    op.drop_table('kullanicilar')
