import os
from motor.motor_asyncio import AsyncIOMotorClient

MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongodb:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "pedidos_db")

client: AsyncIOMotorClient = None
db = None

async def connect_db():
    global client, db
    client = AsyncIOMotorClient(MONGO_URL)
    db = client[DATABASE_NAME]
    print(f"Conectado ao MongoDB: {MONGO_URL}/{DATABASE_NAME}")

async def disconnect_db():
    global client
    if client:
        client.close()
        print("Desconectado do MongoDB")

def get_db():
    return db
