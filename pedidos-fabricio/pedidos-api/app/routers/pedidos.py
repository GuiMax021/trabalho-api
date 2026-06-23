import uuid
import asyncio
from fastapi import APIRouter, HTTPException
from typing import List
from app.models.pedido import PedidoCreate, PedidoResponse, StatusPedido
from app.database import get_db
from app.services.rabbitmq_service import publish_rabbitmq
from app.services.kafka_service import publish_kafka

router = APIRouter()


@router.post("/", response_model=PedidoResponse, status_code=201)
async def criar_pedido(pedido: PedidoCreate):
    """Cadastra um novo pedido, salva no MongoDB e publica eventos no RabbitMQ e Kafka."""
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Banco de dados indisponível")

    pedido_id = str(uuid.uuid4())

    documento = {
        "_id": pedido_id,
        "id": pedido_id,
        "nome_cliente": pedido.nome_cliente,
        "nome_produto": pedido.nome_produto,
        "quantidade": pedido.quantidade,
        "status": StatusPedido.PENDENTE.value
    }

    await db["pedidos"].insert_one(documento)
    print(f"[MongoDB] Pedido salvo: {pedido_id}")

    # Publica eventos de forma assíncrona (sem bloquear a resposta)
    asyncio.create_task(publish_rabbitmq(documento))
    asyncio.create_task(publish_kafka(documento))

    return PedidoResponse(
        id=pedido_id,
        nome_cliente=documento["nome_cliente"],
        nome_produto=documento["nome_produto"],
        quantidade=documento["quantidade"],
        status=documento["status"]
    )


@router.get("/", response_model=List[PedidoResponse])
async def listar_pedidos():
    """Lista todos os pedidos cadastrados no banco de dados."""
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Banco de dados indisponível")

    pedidos = []
    async for doc in db["pedidos"].find():
        pedidos.append(PedidoResponse(
            id=doc["id"],
            nome_cliente=doc["nome_cliente"],
            nome_produto=doc["nome_produto"],
            quantidade=doc["quantidade"],
            status=doc["status"]
        ))

    return pedidos
