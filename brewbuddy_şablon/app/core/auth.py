from datetime import datetime, timedelta, timezone
from typing import Optional
import bcrypt
import jwt
from app.core.config import settings

SECRET_KEY = getattr(settings, "jwt_secret_key", "brewbuddy_super_secret_jwt_key_2026_production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24

def sifre_hashle(sifre: str) -> str:
    sifre_bytes = sifre.encode("utf-8")[:72]
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(sifre_bytes, salt).decode("utf-8")

def sifre_dogrula(duz_sifre: str, hashli_sifre: str) -> bool:
    try:
        sifre_bytes = duz_sifre.encode("utf-8")[:72]
        hash_bytes = hashli_sifre.encode("utf-8")
        return bcrypt.checkpw(sifre_bytes, hash_bytes)
    except Exception:
        return False

def token_olustur(veri: dict, expire_hours: int = ACCESS_TOKEN_EXPIRE_HOURS) -> str:
    kopyalanan = veri.copy()
    expire = datetime.now(timezone.utc) + timedelta(hours=expire_hours)
    kopyalanan.update({"exp": expire})
    return jwt.encode(kopyalanan, SECRET_KEY, algorithm=ALGORITHM)

def token_coz(token: str) -> Optional[dict]:
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except jwt.PyJWTError:
        return None
