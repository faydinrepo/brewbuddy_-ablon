from datetime import datetime
from typing import Any, Optional
from sqlalchemy import ForeignKey, JSON, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Kullanici(Base):
    __tablename__ = "kullanicilar"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    eposta: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    sifre_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    ad: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    olusturuldu: Mapped[datetime] = mapped_column(nullable=False, default=datetime.now)

class Konusma(Base):                     # bir session
    __tablename__ = "konusmalar"
    
    id: Mapped[str] = mapped_column(primary_key=True)          # uuid str
    kullanici_id: Mapped[Optional[int]] = mapped_column(ForeignKey("kullanicilar.id", ondelete="SET NULL"), nullable=True)
    son_erisim: Mapped[datetime] = mapped_column(nullable=False)

class Tur(Base):                         # bir soru-cevap
    __tablename__ = "turlar"
    
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    konusma_id: Mapped[str] = mapped_column(ForeignKey("konusmalar.id", ondelete="CASCADE"), nullable=False)
    soru: Mapped[str] = mapped_column(nullable=False)
    cevap: Mapped[str] = mapped_column(nullable=False)
    kaynaklar: Mapped[Any] = mapped_column(JSON, nullable=True)
    olusturuldu: Mapped[datetime] = mapped_column(nullable=False)

class Telemetri(Base):
    __tablename__ = "telemetri"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    soru: Mapped[str] = mapped_column(nullable=False)
    zenginlestirilmis_soru: Mapped[Optional[str]] = mapped_column(nullable=True)
    kaynak_sayisi: Mapped[int] = mapped_column(default=0)
    sure_ms: Mapped[int] = mapped_column(nullable=False)
    olusturuldu: Mapped[datetime] = mapped_column(nullable=False, default=datetime.now)
