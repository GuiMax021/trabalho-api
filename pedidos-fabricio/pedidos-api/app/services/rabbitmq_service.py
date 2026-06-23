import os
import json
import aio_pika
import asyncio

RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")
QUEUE_NAME = "pedidos_criados"


async def publish_rabbitmq(pedido: dict, max_retries: int = 5):
    """Publica uma mensagem no RabbitMQ informando que um pedido foi criado."""
    for attempt in range(max_retries):
        try:
            connection = await aio_pika.connect_robust(RABBITMQ_URL)
            async with connection:
                channel = await connection.channel()
                await channel.declare_queue(QUEUE_NAME, durable=True)

                mensagem = {
                    "evento": "PEDIDO_CRIADO",
                    "pedido_id": pedido["id"],
                    "nome_cliente": pedido["nome_cliente"],
                    "nome_produto": pedido["nome_produto"],
                    "quantidade": pedido["quantidade"],
                    "status": pedido["status"]
                }

                await channel.default_exchange.publish(
                    aio_pika.Message(
                        body=json.dumps(mensagem).encode(),
                        delivery_mode=aio_pika.DeliveryMode.PERSISTENT
                    ),
                    routing_key=QUEUE_NAME
                )
                print(f"[RabbitMQ] Mensagem publicada para pedido: {pedido['id']}")
                return
        except Exception as e:
            print(f"[RabbitMQ] Tentativa {attempt + 1}/{max_retries} falhou: {e}")
            if attempt < max_retries - 1:
                await asyncio.sleep(3)
            else:
                print(f"[RabbitMQ] Falha ao publicar após {max_retries} tentativas.")
