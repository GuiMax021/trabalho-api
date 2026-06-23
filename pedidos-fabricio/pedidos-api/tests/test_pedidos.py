import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
from httpx import AsyncClient, ASGITransport
from app.main import app


# ─── Fixtures ────────────────────────────────────────────────────────────────

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_db():
    """Banco de dados MongoDB mockado."""
    db = MagicMock()
    db["pedidos"].insert_one = AsyncMock(return_value=MagicMock(inserted_id="test-id"))

    async def fake_find(*args, **kwargs):
        docs = [
            {
                "id": "test-id-1",
                "nome_cliente": "Maria Souza",
                "nome_produto": "Teclado Mecânico",
                "quantidade": 1,
                "status": "PENDENTE"
            }
        ]
        for doc in docs:
            yield doc

    db["pedidos"].find = fake_find
    return db


# ─── Testes ───────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_criar_pedido(mock_db):
    """Deve criar um pedido com sucesso e retornar status 201."""
    with patch("app.routers.pedidos.get_db", return_value=mock_db), \
         patch("app.routers.pedidos.publish_rabbitmq", new_callable=AsyncMock), \
         patch("app.routers.pedidos.publish_kafka", new_callable=AsyncMock), \
         patch("asyncio.create_task"):

        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            payload = {
                "nome_cliente": "Carlos Almeida",
                "nome_produto": "Monitor LG",
                "quantidade": 1
            }
            response = await client.post("/pedidos/", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert data["nome_cliente"] == "Carlos Almeida"
    assert data["nome_produto"] == "Monitor LG"
    assert data["quantidade"] == 1
    assert data["status"] == "PENDENTE"
    assert "id" in data


@pytest.mark.asyncio
async def test_criar_pedido_campos_obrigatorios():
    """Deve retornar 422 quando campos obrigatórios estiverem faltando."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.post("/pedidos/", json={})

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_criar_pedido_quantidade_invalida(mock_db):
    """Deve retornar 422 quando a quantidade for zero ou negativa."""
    with patch("app.routers.pedidos.get_db", return_value=mock_db):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            payload = {
                "nome_cliente": "Ana Lima",
                "nome_produto": "Cadeira Gamer",
                "quantidade": 0
            }
            response = await client.post("/pedidos/", json=payload)

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_listar_pedidos(mock_db):
    """Deve retornar a lista de pedidos cadastrados."""
    with patch("app.routers.pedidos.get_db", return_value=mock_db):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.get("/pedidos/")

    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 1
    assert data[0]["nome_cliente"] == "Maria Souza"
    assert data[0]["status"] == "PENDENTE"


@pytest.mark.asyncio
async def test_listar_pedidos_estrutura(mock_db):
    """Deve garantir que cada pedido retornado possui todos os campos esperados."""
    with patch("app.routers.pedidos.get_db", return_value=mock_db):
        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            response = await client.get("/pedidos/")

    assert response.status_code == 200
    pedido = response.json()[0]
    campos_esperados = {"id", "nome_cliente", "nome_produto", "quantidade", "status"}
    assert campos_esperados.issubset(pedido.keys())


@pytest.mark.asyncio
async def test_status_inicial_pendente(mock_db):
    """O status inicial de todo pedido criado deve ser PENDENTE."""
    with patch("app.routers.pedidos.get_db", return_value=mock_db), \
         patch("app.routers.pedidos.publish_rabbitmq", new_callable=AsyncMock), \
         patch("app.routers.pedidos.publish_kafka", new_callable=AsyncMock), \
         patch("asyncio.create_task"):

        async with AsyncClient(
            transport=ASGITransport(app=app), base_url="http://test"
        ) as client:
            payload = {
                "nome_cliente": "Lucas Ferreira",
                "nome_produto": "Headset Sony",
                "quantidade": 3
            }
            response = await client.post("/pedidos/", json=payload)

    assert response.status_code == 201
    assert response.json()["status"] == "PENDENTE"


@pytest.mark.asyncio
async def test_root():
    """Deve retornar 200 na rota raiz."""
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as client:
        response = await client.get("/")

    assert response.status_code == 200
