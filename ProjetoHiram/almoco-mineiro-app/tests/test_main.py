from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from main import app
from database import Base, get_db
import pytest

# Setup Test Database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Override Dependency
def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="module")
def client():
    # Create tables
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    # Drop tables
    Base.metadata.drop_all(bind=engine)

def test_create_convidado(client):
    response = client.post(
        "/api/v1/convidados/",
        json={
            "nome": "Teste Silva",
            "num_convite": "T001",
            "status_pagamento": "Pago",
            "forma_pagamento": "Pix"
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["nome"] == "Teste Silva"
    assert data["num_convite"] == "T001"

def test_check_in(client):
    # 1. Check-in
    response = client.post(
        "/api/v1/checkin/",
        json={"num_convite": "T001"}
    )
    assert response.status_code == 200
    assert "message" in response.json()

    # 2. Duplicate Check-in
    response = client.post(
        "/api/v1/checkin/",
        json={"num_convite": "T001"}
    )
    assert response.status_code == 400 # Already checked in

def test_create_produto(client):
    response = client.post(
        "/api/v1/produtos/",
        json={
            "nome": "Coca Cola",
            "custo": 2.50,
            "preco_venda": 5.00,
            "estoque_inicial": 10,
            "categoria": "Bebida"
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["nome"] == "Coca Cola"
    assert data["estoque_atual"] == 10

def test_venda(client):
    # 1. Get Product ID (assuming it's 1 from previous test)
    # But let's fetch it to be sure
    response = client.get("/api/v1/produtos/")
    prod_id = response.json()[0]["id"]

    # 2. Sell
    response = client.post(
        "/api/v1/venda/",
        json={
            "itens": [{"produto_id": prod_id, "quantidade": 2}],
            "forma_pagamento": "Dinheiro"
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_geral"] == 10.00 # 2 * 5.00

    # 3. Verify Stock
    response = client.get("/api/v1/produtos/")
    prod = response.json()[0]
    assert prod["estoque_atual"] == 8 # 10 - 2

def test_static_files(client):
    """Test if static files are being served correctly."""
    response = client.get("/static/js/tailwindcss.js")
    assert response.status_code == 200
    assert len(response.content) > 0
