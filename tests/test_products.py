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


# --- Product tests ---

def test_create_product():
    resp = client.post("/api/products", json={"name": "Test Story", "story_type": "feature", "story_points": 5})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Test Story"
    assert data["status"] == "backlog"
    assert data["story_type"] == "feature"
    assert data["story_points"] == 5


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
    resp = client.put(f"/api/products/{product_id}", json={"name": "New", "status": "in-progress", "story_points": 8})
    assert resp.json()["name"] == "New"
    assert resp.json()["status"] == "in-progress"
    assert resp.json()["story_points"] == 8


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


def test_filter_by_sprint():
    sprint = client.post("/api/sprints", json={"name": "Sprint 1"}).json()
    client.post("/api/products", json={"name": "In Sprint", "sprint_id": sprint["id"]})
    client.post("/api/products", json={"name": "No Sprint", "sprint_id": None})
    resp = client.get(f"/api/products?sprint_id={sprint['id']}")
    assert len(resp.json()) == 1
    assert resp.json()[0]["name"] == "In Sprint"


def test_stats():
    client.post("/api/products", json={"name": "A", "status": "backlog", "story_points": 3})
    client.post("/api/products", json={"name": "B", "status": "done", "story_points": 5})
    resp = client.get("/api/products/stats")
    data = resp.json()
    assert data["total"] == 2
    assert data["total_points"] == 8
    assert data["done_points"] == 5


# --- Sprint tests ---

def test_create_sprint():
    resp = client.post("/api/sprints", json={"name": "Sprint 1", "goal": "Ship MVP"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Sprint 1"
    assert data["status"] == "planning"


def test_list_sprints():
    client.post("/api/sprints", json={"name": "Sprint 1"})
    client.post("/api/sprints", json={"name": "Sprint 2"})
    resp = client.get("/api/sprints")
    assert len(resp.json()) == 2


def test_update_sprint():
    resp = client.post("/api/sprints", json={"name": "Sprint 1"})
    sid = resp.json()["id"]
    resp = client.put(f"/api/sprints/{sid}", json={"name": "Sprint 1", "status": "active"})
    assert resp.json()["status"] == "active"


def test_delete_sprint():
    resp = client.post("/api/sprints", json={"name": "Bye"})
    sid = resp.json()["id"]
    resp = client.delete(f"/api/sprints/{sid}")
    assert resp.status_code == 204


def test_velocity():
    s1 = client.post("/api/sprints", json={"name": "S1", "status": "completed"}).json()
    client.post("/api/products", json={"name": "A", "status": "done", "story_points": 5, "sprint_id": s1["id"]})
    client.post("/api/products", json={"name": "B", "status": "done", "story_points": 3, "sprint_id": s1["id"]})
    resp = client.get("/api/products/velocity")
    data = resp.json()
    assert len(data) == 1
    assert data[0]["completed_points"] == 8


def test_agile_workflow():
    sprint = client.post("/api/sprints", json={"name": "Sprint 1", "status": "active"}).json()
    story = client.post("/api/products", json={
        "name": "Login feature",
        "story_type": "feature",
        "story_points": 5,
        "status": "backlog",
        "sprint_id": sprint["id"],
    }).json()
    for status in ["ready", "in-progress", "review", "done"]:
        resp = client.put(f"/api/products/{story['id']}", json={**story, "status": status})
        assert resp.json()["status"] == status
