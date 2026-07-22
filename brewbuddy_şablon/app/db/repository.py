from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Konusma, Tur
from app.core.config import settings

async def gecmis_getir(db: AsyncSession, sid: str) -> list[tuple[str, str]]:
    # Son settings.max_history kadar tur getir (ORDER BY olusturuldu DESC LIMIT n)
    result = await db.execute(
        select(Tur)
        .where(Tur.konusma_id == sid)
        .order_by(Tur.olusturuldu.desc())
        .limit(settings.max_history)
    )
    turlar = result.scalars().all()
    # Kronolojik sıra için listeyi tersine çeviriyoruz (eskiden yeniye)
    turlar_list = list(turlar)
    turlar_list.reverse()
    return [(t.soru, t.cevap) for t in turlar_list]

async def tur_ekle(db: AsyncSession, sid: str, soru: str, cevap: str):
    now = datetime.now()
    
    # Konusma var mı kontrol et, yoksa oluştur
    result = await db.execute(select(Konusma).where(Konusma.id == sid))
    konusma = result.scalar_one_or_none()
    
    if not konusma:
        konusma = Konusma(id=sid, son_erisim=now)
        db.add(konusma)
    else:
        konusma.son_erisim = now
    
    # Yeni turu ekle
    yeni_tur = Tur(konusma_id=sid, soru=soru, cevap=cevap, olusturuldu=now)
    db.add(yeni_tur)
    await db.flush()

async def ttl_uygula(db: AsyncSession, sid: str):
    now = datetime.now()
    result = await db.execute(select(Konusma).where(Konusma.id == sid))
    konusma = result.scalar_one_or_none()
    
    if konusma:
        time_diff = (now - konusma.son_erisim).total_seconds()
        if time_diff > settings.session_ttl_sn:
            # Konuşmayı sil (CASCADE sayesinde turları da silinecektir)
            await db.delete(konusma)
            await db.flush()

async def sifirla(db: AsyncSession, sid: str):
    # Konuşmayı sil (CASCADE sayesinde turları da silinecektir)
    result = await db.execute(select(Konusma).where(Konusma.id == sid))
    konusma = result.scalar_one_or_none()
    if konusma:
        await db.delete(konusma)
        await db.flush()
