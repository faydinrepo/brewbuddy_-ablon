from datetime import datetime
from typing import Any
from sqlalchemy import ForeignKey, JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Konusma(Base):                     # bir session
    __tablename__ = "konusmalar"
    
    id: Mapped[str] = mapped_column(primary_key=True)          # uuid str
    son_erisim: Mapped[datetime] = mapped_column(nullable=False)

class Tur(Base):                         # bir soru-cevap
    __tablename__ = "turlar"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    konusma_id: Mapped[str] = mapped_column(ForeignKey("konusmalar.id", ondelete="CASCADE"), nullable=False)
    soru: Mapped[str] = mapped_column(nullable=False)
    cevap: Mapped[str] = mapped_column(nullable=False)
    kaynaklar: Mapped[Any] = mapped_column(JSON, nullable=True)
    olusturuldu: Mapped[datetime] = mapped_column(nullable=False)
