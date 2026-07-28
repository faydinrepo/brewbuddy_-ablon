import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_auth_register_login_me(client: AsyncClient):
    eposta = "testuser_2026@brewbuddy.com"
    sifre = "secret123456"

    # 1. Register test
    reg_res = await client.post("/v1/auth/register", json={"eposta": eposta, "sifre": sifre, "ad": "Test User"})
    assert reg_res.status_code == 200
    reg_data = reg_res.json()
    assert reg_data["durum"] == "basarili"
    assert "access_token" in reg_data
    token = reg_data["access_token"]

    # 2. Login test
    log_res = await client.post("/v1/auth/login", json={"eposta": eposta, "sifre": sifre})
    assert log_res.status_code == 200
    log_data = log_res.json()
    assert log_data["kullanici"]["eposta"] == eposta

    # 3. Me profile test
    me_res = await client.get("/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me_res.status_code == 200
    me_data = me_res.json()
    assert me_data["eposta"] == eposta

@pytest.mark.asyncio
async def test_rate_limit_exceeded(client: AsyncClient):
    from app.main import app
    app.state.limiter.enabled = True
    statuses = []
    for i in range(9):
        res = await client.post("/v1/chat", json={"soru": "merhaba", "session_id": "test_ratelimit_session"})
        statuses.append(res.status_code)
    app.state.limiter.enabled = False
    
    # En az 1 isteğin 429 Too Many Requests dönmesi gerekir
    assert 429 in statuses
