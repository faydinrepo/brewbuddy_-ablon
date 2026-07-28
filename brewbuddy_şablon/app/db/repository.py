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

async def oturumlari_getir(db: AsyncSession) -> list[dict]:
    # Tüm oturumları son erişim tarihine göre getir
    result = await db.execute(
        select(Konusma).order_by(Konusma.son_erisim.desc())
    )
    konusmalar = result.scalars().all()
    
    oturum_listesi = []
    for k in konusmalar:
        # İlk yaptığı soruyu başlık olarak al
        tur_res = await db.execute(
            select(Tur.soru)
            .where(Tur.konusma_id == k.id)
            .order_by(Tur.olusturuldu.asc())
            .limit(1)
        )
        ilk_soru = tur_res.scalar_one_or_none() or "Yeni Sohbet"
        oturum_listesi.append({
            "session_id": k.id,
            "baslik": ilk_soru[:30] + ("..." if len(ilk_soru) > 30 else ""),
            "son_erisim": k.son_erisim.isoformat() if k.son_erisim else None
        })
    return oturum_listesi

async def oturum_detay_getir(db: AsyncSession, sid: str) -> list[dict]:
    # Bir oturuma ait tüm mesajları kronolojik sırayla getir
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

async def tur_ekle(db: AsyncSession, sid: str, soru: str, cevap: str, kaynaklar: list = None):
    now = datetime.now()
    
    # Konusma var mı kontrol et, yoksa oluştur
    result = await db.execute(select(Konusma).where(Konusma.id == sid))
    konusma = result.scalar_one_or_none()
    
    if not konusma:
        konusma = Konusma(id=sid, son_erisim=now)
        db.add(konusma)
    else:
        konusma.son_erisim = now
    
    # Yeni turu ekle (kaynaklar ile birlikte)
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
