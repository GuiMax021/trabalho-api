from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class StatusPedido(str, Enum):
    PENDENTE = "PENDENTE"
    CONFIRMADO = "CONFIRMADO"
    CANCELADO = "CANCELADO"


class PedidoCreate(BaseModel):
    nome_cliente: str = Field(..., min_length=1, description="Nome do cliente")
    nome_produto: str = Field(..., min_length=1, description="Nome do produto")
    quantidade: int = Field(..., gt=0, description="Quantidade do produto")

    class Config:
        json_schema_extra = {
            "example": {
                "nome_cliente": "João Silva",
                "nome_produto": "Notebook Dell",
                "quantidade": 2
            }
        }


class PedidoResponse(BaseModel):
    id: str
    nome_cliente: str
    nome_produto: str
    quantidade: int
    status: StatusPedido

    class Config:
        json_schema_extra = {
            "example": {
                "id": "abc123",
                "nome_cliente": "João Silva",
                "nome_produto": "Notebook Dell",
                "quantidade": 2,
                "status": "PENDENTE"
            }
        }
