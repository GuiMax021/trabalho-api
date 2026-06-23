import os
import json
import asyncio
from aiokafka import AIOKafkaProducer

KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:9092")
KAFKA_TOPIC = "pedidos"


async def publish_kafka(pedido: dict, max_retries: int = 5):
    """Publica um evento no Kafka informando que um pedido foi criado."""
    for attempt in range(max_retries):
        try:
            producer = AIOKafkaProducer(
                bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
                value_serializer=lambda v: json.dumps(v).encode("utf-8")
            )
            await producer.start()
            try:
                evento = {
                    "evento": "PEDIDO_CRIADO",
                    "pedido_id": pedido["id"],
                    "nome_cliente": pedido["nome_cliente"],
                    "nome_produto": pedido["nome_produto"],
                    "quantidade": pedido["quantidade"],
                    "status": pedido["status"]
                }

                await producer.send_and_wait(KAFKA_TOPIC, evento)
                print(f"[Kafka] Evento publicado para pedido: {pedido['id']}")
                return
            finally:
                await producer.stop()
        except Exception as e:
            print(f"[Kafka] Tentativa {attempt + 1}/{max_retries} falhou: {e}")
            if attempt < max_retries - 1:
                await asyncio.sleep(3)
            else:
                print(f"[Kafka] Falha ao publicar após {max_retries} tentativas.")
