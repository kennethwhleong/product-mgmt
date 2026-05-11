import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DB_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestSession()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_create_product():
    resp = client.post("/api/products", json={"name": "Test Product"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Test Product"
    assert data["status"] == "backlog"


def test_list_products():
    client.post("/api/products", json={"name": "A"})
    client.post("/api/products", json={"name": "B"})
    resp = client.get("/api/products")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


def test_get_product():
    resp = client.post("/api/products", json={"name": "X"})
    product_id = resp.json()["id"]
    resp = client.get(f"/api/products/{product_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "X"


def test_update_product():
    resp = client.post("/api/products", json={"name": "Old"})
    product_id = resp.json()["id"]
    resp = client.put(f"/api/products/{product_id}", json={"name": "New", "status": "in-progress"})
    assert resp.json()["name"] == "New"
    assert resp.json()["status"] == "in-progress"


def test_delete_product():
    resp = client.post("/api/products", json={"name": "Bye"})
    product_id = resp.json()["id"]
    resp = client.delete(f"/api/products/{product_id}")
    assert resp.status_code == 204
    resp = client.get(f"/api/products/{product_id}")
    assert resp.status_code == 404


def test_filter_by_status():
    client.post("/api/products", json={"name": "A", "status": "backlog"})
    client.post("/api/products", json={"name": "B", "status": "done"})
    resp = client.get("/api/products?status=done")
    assert len(resp.json()) == 1
    assert resp.json()[0]["name"] == "B"
