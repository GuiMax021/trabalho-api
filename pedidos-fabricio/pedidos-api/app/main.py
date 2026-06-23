from fastapi import FastAPI
from app.routers import pedidos
from app.database import connect_db, disconnect_db

app = FastAPI(
    title="API de Gerenciamento de Pedidos",
    description="API para gerenciamento de pedidos com MongoDB, RabbitMQ e Kafka",
    version="1.0.0"
)

@app.on_event("startup")
async def startup():
    await connect_db()

@app.on_event("shutdown")
async def shutdown():
    await disconnect_db()

app.include_router(pedidos.router, prefix="/pedidos", tags=["Pedidos"])

@app.get("/")
async def root():
    return {"message": "API de Gerenciamento de Pedidos - Online"}
