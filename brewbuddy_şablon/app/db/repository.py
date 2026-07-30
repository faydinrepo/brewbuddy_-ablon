from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import Konusma, Tur, Telemetri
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

async def oturumlari_getir(db: AsyncSession, kullanici_id: int | None = None) -> list[dict]:
    # Oturumları son erişim tarihine göre ve ilk soru ile birlikte tek sorguda getir (N+1 optimizasyonu)
    subq = (
        select(Tur.soru)
        .where(Tur.konusma_id == Konusma.id)
        .order_by(Tur.olusturuldu.asc())
        .limit(1)
        .scalar_subquery()
    )
    
    stmt = select(Konusma, subq.label("ilk_soru")).order_by(Konusma.son_erisim.desc())
    if kullanici_id is not None:
        stmt = stmt.where(Konusma.kullanici_id == kullanici_id)
        
    result = await db.execute(stmt)
    rows = result.all()
    
    oturum_listesi = []
    for k, ilk_soru in rows:
        baslik_metni = ilk_soru or "Yeni Sohbet"
        oturum_listesi.append({
            "session_id": k.id,
            "baslik": baslik_metni[:30] + ("..." if len(baslik_metni) > 30 else ""),
            "son_erisim": k.son_erisim.isoformat() if k.son_erisim else None
        })
    return oturum_listesi

async def oturum_detay_getir(db: AsyncSession, sid: str, kullanici_id: int | None = None) -> list[dict]:
    if kullanici_id is not None:
        k_res = await db.execute(select(Konusma).where(Konusma.id == sid, Konusma.kullanici_id == kullanici_id))
        if not k_res.scalar_one_or_none():
            return []

    result = await db.execute(
        select(Tur)
        .where(Tur.konusma_id == sid)
        .order_by(Tur.olusturuldu.asc())
    )
    turlar = result.scalars().all()
    mesajlar = []
    for t in turlar:
        mesajlar.append({"rol": "kullanici", "metin": t.soru})
        mesajlar.append({"rol": "asistan", "metin": t.cevap, "kaynaklar": t.kaynaklar})
    return mesajlar

async def tur_ekle(db: AsyncSession, sid: str, soru: str, cevap: str, kaynaklar: list = None, kullanici_id: int | None = None):
    now = datetime.now()
    
    result = await db.execute(select(Konusma).where(Konusma.id == sid))
    konusma = result.scalar_one_or_none()
    
    if not konusma:
        konusma = Konusma(id=sid, kullanici_id=kullanici_id, son_erisim=now)
        db.add(konusma)
    else:
        konusma.son_erisim = now
        if kullanici_id is not None and konusma.kullanici_id is None:
            konusma.kullanici_id = kullanici_id
    
    yeni_tur = Tur(konusma_id=sid, soru=soru, cevap=cevap, kaynaklar=kaynaklar, olusturuldu=now)
    db.add(yeni_tur)
    await db.flush()

async def ttl_uygula(db: AsyncSession, sid: str):
    now = datetime.now()
    result = await db.execute(select(Konusma).where(Konusma.id == sid))
    konusma = result.scalar_one_or_none()
    
    if konusma:
        time_diff = (now - konusma.son_erisim).total_seconds()
        if time_diff > settings.session_ttl_sn:
            await db.delete(konusma)
            await db.flush()

async def sifirla(db: AsyncSession, sid: str, kullanici_id: int | None = None):
    stmt = select(Konusma).where(Konusma.id == sid)
    if kullanici_id is not None:
        stmt = stmt.where(Konusma.kullanici_id == kullanici_id)
        
    result = await db.execute(stmt)
    konusma = result.scalar_one_or_none()
    if konusma:
        await db.delete(konusma)
        await db.flush()

async def telemetri_ekle(db: AsyncSession, soru: str, zenginlestirilmis_soru: str, kaynak_sayisi: int, sure_ms: int):
    t = Telemetri(
        soru=soru,
        zenginlestirilmis_soru=zenginlestirilmis_soru,
        kaynak_sayisi=kaynak_sayisi,
        sure_ms=sure_ms,
        olusturuldu=datetime.now()
    )
    db.add(t)
    await db.flush()

async def telemetri_getir(db: AsyncSession, limit: int = 30):
    res = await db.execute(select(Telemetri).order_by(Telemetri.olusturuldu.desc()).limit(limit))
    return res.scalars().all()
