from fastapi import APIRouter, Depends, HTTPException, Header, status
from pydantic import BaseModel, EmailStr
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.db.models import Kullanici
from app.core.auth import sifre_hashle, sifre_dogrula, token_olustur, token_coz

router = APIRouter()

class RegisterIn(BaseModel):
    eposta: EmailStr
    sifre: str
    ad: str | None = None

class LoginIn(BaseModel):
    eposta: EmailStr
    sifre: str

async def get_mevcut_kullanici(
    authorization: str | None = Header(None),
    db: AsyncSession = Depends(get_db)
) -> Kullanici | None:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization.replace("Bearer ", "").strip()
    payload = token_coz(token)
    if not payload or "sub" not in payload:
        return None

    res = await db.execute(select(Kullanici).where(Kullanici.eposta == payload["sub"]))
    return res.scalar_one_or_none()

async def get_zorunlu_kullanici(
    kullanici: Kullanici | None = Depends(get_mevcut_kullanici)
) -> Kullanici:
    if not kullanici:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Oturum açmanız gerekmektedir."
        )
    return kullanici

@router.post("/register")
async def register(body: RegisterIn, db: AsyncSession = Depends(get_db)):
    if len(body.sifre) < 6:
        raise HTTPException(status_code=400, detail="Şifre en az 6 karakter olmalıdır.")

    res = await db.execute(select(Kullanici).where(Kullanici.eposta == body.eposta))
    mevcut = res.scalar_one_or_none()
    if mevcut:
        raise HTTPException(status_code=400, detail="Bu e-posta adresi zaten kayıtlı.")

    yeni_kullanici = Kullanici(
        eposta=body.eposta,
        sifre_hash=sifre_hashle(body.sifre),
        ad=body.ad or body.eposta.split("@")[0]
    )
    db.add(yeni_kullanici)
    await db.commit()
    await db.refresh(yeni_kullanici)

    token = token_olustur({"sub": yeni_kullanici.eposta, "id": yeni_kullanici.id})
    return {
        "durum": "basarili",
        "access_token": token,
        "token_type": "bearer",
        "kullanici": {
            "id": yeni_kullanici.id,
            "eposta": yeni_kullanici.eposta,
            "ad": yeni_kullanici.ad
        }
    }

@router.post("/login")
async def login(body: LoginIn, db: AsyncSession = Depends(get_db)):
    res = await db.execute(select(Kullanici).where(Kullanici.eposta == body.eposta))
    kullanici = res.scalar_one_or_none()
    if not kullanici or not sifre_dogrula(body.sifre, kullanici.sifre_hash):
        raise HTTPException(status_code=401, detail="E-posta veya şifre hatalı.")

    token = token_olustur({"sub": kullanici.eposta, "id": kullanici.id})
    return {
        "access_token": token,
        "token_type": "bearer",
        "kullanici": {
            "id": kullanici.id,
            "eposta": kullanici.eposta,
            "ad": kullanici.ad
        }
    }

@router.get("/me")
async def me(kullanici: Kullanici | None = Depends(get_mevcut_kullanici)):
    if not kullanici:
        raise HTTPException(status_code=401, detail="Geçersiz veya süresi dolmuş oturum.")
    return {
        "id": kullanici.id,
        "eposta": kullanici.eposta,
        "ad": kullanici.ad,
        "olusturuldu": kullanici.olusturuldu.isoformat()
    }

@router.get("/users")
async def get_kullanicilar(
    db: AsyncSession = Depends(get_db),
    _me: Kullanici = Depends(get_zorunlu_kullanici)
):
    res = await db.execute(select(Kullanici).order_by(Kullanici.id.desc()))
    kullanicilar = res.scalars().all()
    return [
        {
            "id": u.id,
            "eposta": u.eposta,
            "ad": u.ad or "Kullanıcı",
            "olusturuldu": u.olusturuldu.strftime("%d.%m.%Y %H:%M") if u.olusturuldu else "-"
        }
        for u in kullanicilar
    ]
