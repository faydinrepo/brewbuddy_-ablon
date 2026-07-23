import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_chat_yeni_session(client: AsyncClient):
    response = await client.post("/v1/chat", json={"soru": "E01 hatasi nedir?"})
    assert response.status_code == 200
    data = response.json()
    assert "session_id" in data
    assert "cevap" in data
    assert isinstance(data["kaynaklar"], list)

@pytest.mark.asyncio
async def test_chat_gecmis_hatirlar(client: AsyncClient):
    # 1. tur -> session_id al
    res1 = await client.post("/v1/chat", json={"soru": "E01 hatasi ne demek?"})
    assert res1.status_code == 200
    sid = res1.json()["session_id"]
    
    # 2. tur aynı id ile -> veritabanındaki oturum geçmişini kullanarak cevap verir
    res2 = await client.post("/v1/chat", json={"soru": "bu hatanın cozumu nedir?", "session_id": sid})
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["session_id"] == sid
    assert len(data2["cevap"]) > 0

@pytest.mark.asyncio
async def test_reset(client: AsyncClient):
    # 1. tur at -> session_id al
    res1 = await client.post("/v1/chat", json={"soru": "E01 hatasi nedir?"})
    assert res1.status_code == 200
    sid = res1.json()["session_id"]
    
    # /v1/reset çağır
    res_reset = await client.post("/v1/reset", json={"session_id": sid})
    assert res_reset.status_code == 200
    assert res_reset.json()["durum"] == "temizlendi"
    
    # Aynı id ile tekrar sor -> geçmiş silindiği için hatırlamamalı
    res2 = await client.post("/v1/chat", json={"soru": "biz az once hangi hatadan bahsediyorduk?", "session_id": sid})
    assert res2.status_code == 200
    cevap2 = res2.json()["cevap"].lower()
    assert "bu bilgi elimde yok" in cevap2 or "e01" not in cevap2

@pytest.mark.asyncio
async def test_olmayan_session_reset_500_vermez(client: AsyncClient):
    # Olmayan bir session ID ile reset atıldığında 500 vermemeli (idempotent olmalı)
    response = await client.post("/v1/reset", json={"session_id": "olmayan-rastgele-session-12345"})
    assert response.status_code == 200
    assert response.json()["durum"] == "temizlendi"

@pytest.mark.asyncio
async def test_health_liveness(client: AsyncClient):
    # Liveness DB'ye bakmaz — her zaman 200
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["durum"] == "ok"

@pytest.mark.asyncio
async def test_ready_readiness(client: AsyncClient):
    # DB + vektör deposu ayakta olduğunda readiness 200
    response = await client.get("/ready")
    assert response.status_code == 200
    assert response.json()["durum"] == "ok"

@pytest.mark.asyncio
async def test_istek_id_header(client: AsyncClient):
    # Her yanıtta izlenebilir X-Request-ID header'ı olmalı
    response = await client.get("/health")
    assert response.headers.get("X-Request-ID")

@pytest.mark.asyncio
async def test_chat_stream(client: AsyncClient):
    response = await client.post("/v1/chat/stream", json={"soru": "E01 hatasi ne demek?"})
    assert response.status_code == 200
    assert "text/event-stream" in response.headers.get("content-type", "")
    assert len(response.text) > 0
    assert "data:" in response.text
