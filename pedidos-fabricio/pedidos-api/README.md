# API de Gerenciamento de Pedidos

API REST desenvolvida com **FastAPI**, **MongoDB**, **RabbitMQ** e **Kafka** para gerenciamento de pedidos de e-commerce.

---

## Tecnologias

| Tecnologia | Função |
|---|---|
| FastAPI | Framework da API REST |
| MongoDB | Banco de dados NoSQL |
| RabbitMQ | Mensageria (fila de pedidos) |
| Apache Kafka | Streaming de eventos |
| Zookeeper | Coordenação do Kafka |
| Docker Compose | Orquestração dos containers |

---

## Estrutura do Projeto

```
pedidos-api/
├── app/
│   ├── main.py                  # Aplicação FastAPI
│   ├── database.py              # Conexão MongoDB
│   ├── models/
│   │   └── pedido.py            # Modelos Pydantic
│   ├── routers/
│   │   └── pedidos.py           # Endpoints da API
│   └── services/
│       ├── rabbitmq_service.py  # Publicação RabbitMQ
│       └── kafka_service.py     # Publicação Kafka
├── tests/
│   ├── conftest.py
│   └── test_pedidos.py          # Testes automatizados
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pytest.ini
└── README.md
```

---

## Pré-requisitos

- [Docker](https://docs.docker.com/get-docker/) instalado
- [Docker Compose](https://docs.docker.com/compose/install/) instalado

Verifique com:
```bash
docker --version
docker compose version
```

---

## Como Executar

### 1. Clone ou copie o projeto

```bash
cd pedidos-api
```

### 2. Suba todos os serviços com um único comando

```bash
docker compose up --build
```

> Na primeira execução, o Docker fará o download das imagens (~2-3 min). Aguarde todos os serviços iniciarem.

### 3. Verifique que a API está online

Acesse no navegador: http://localhost:8000

Ou via curl:
```bash
curl http://localhost:8000
```

---

## Endpoints da API

### Documentação interativa (Swagger)
http://localhost:8000/docs

### Criar um Pedido
```
POST /pedidos/
```

**Corpo da requisição:**
```json
{
  "nome_cliente": "João Silva",
  "nome_produto": "Notebook Dell",
  "quantidade": 2
}
```

**Resposta (201):**
```json
{
  "id": "3f2a1b4c-...",
  "nome_cliente": "João Silva",
  "nome_produto": "Notebook Dell",
  "quantidade": 2,
  "status": "PENDENTE"
}
```

### Listar Pedidos
```
GET /pedidos/
```

**Resposta (200):**
```json
[
  {
    "id": "3f2a1b4c-...",
    "nome_cliente": "João Silva",
    "nome_produto": "Notebook Dell",
    "quantidade": 2,
    "status": "PENDENTE"
  }
]
```

---

## Testando com curl

```bash
# Criar pedido
curl -X POST http://localhost:8000/pedidos/ \
  -H "Content-Type: application/json" \
  -d '{"nome_cliente":"Maria","nome_produto":"Teclado","quantidade":1}'

# Listar pedidos
curl http://localhost:8000/pedidos/
```

---

## Painéis de Monitoramento

| Serviço | URL | Usuário | Senha |
|---|---|---|---|
| API Swagger | http://localhost:8000/docs | - | - |
| RabbitMQ UI | http://localhost:15672 | guest | guest |
| MongoDB | localhost:27017 | - | - |

---

## Executar os Testes

### Opção 1 — Rodar dentro do container da API

```bash
docker compose exec api pytest -v
```

### Opção 2 — Rodar localmente (com ambiente Python)

```bash
# Criar ambiente virtual
python -m venv venv
source venv/bin/activate       # Linux/Mac
venv\Scripts\activate          # Windows

# Instalar dependências
pip install -r requirements.txt

# Executar testes
pytest -v
```

**Saída esperada:**
```
tests/test_pedidos.py::test_criar_pedido PASSED
tests/test_pedidos.py::test_criar_pedido_campos_obrigatorios PASSED
tests/test_pedidos.py::test_criar_pedido_quantidade_invalida PASSED
tests/test_pedidos.py::test_listar_pedidos PASSED
tests/test_pedidos.py::test_listar_pedidos_estrutura PASSED
tests/test_pedidos.py::test_status_inicial_pendente PASSED
tests/test_pedidos.py::test_root PASSED
```

---

## Parar o ambiente

```bash
docker compose down
```

Para remover também os dados persistidos (volumes):
```bash
docker compose down -v
```

---

## Fluxo de Dados

```
Cliente HTTP
     │
     ▼
  FastAPI (POST /pedidos/)
     │
     ├──► MongoDB  (salva o pedido)
     ├──► RabbitMQ (publica mensagem na fila "pedidos_criados")
     └──► Kafka    (publica evento no tópico "pedidos")
```

Ao criar um pedido:
1. Um UUID é gerado como identificador único
2. O pedido é salvo no MongoDB com status **PENDENTE**
3. Uma mensagem é publicada na fila RabbitMQ `pedidos_criados`
4. Um evento é publicado no tópico Kafka `pedidos`
