import pytest
from fastapi.testclient import TestClient
from sqlalchemy import StaticPool, create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import get_db
from app.db.models import Base
from app.main import app


@pytest.fixture
def client():
    """Test client that uses a fresh in-memory SQLite database, not MySQL."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine)

    def get_test_db():
        db = TestSession()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = get_test_db
    yield TestClient(app)
    app.dependency_overrides.clear()
    engine.dispose()


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_and_get_item(client):
    response = client.post("/items", json={"name": "Book", "description": "A book"})
    assert response.status_code == 201
    item = response.json()
    assert item["name"] == "Book"

    assert client.get(f"/items/{item['id']}").json() == item
    assert client.get("/items").json() == [item]


def test_update_item(client):
    item_id = client.post("/items", json={"name": "Old"}).json()["id"]

    response = client.put(f"/items/{item_id}", json={"name": "New"})
    assert response.status_code == 200
    assert client.get(f"/items/{item_id}").json()["name"] == "New"


def test_delete_item(client):
    item_id = client.post("/items", json={"name": "Book"}).json()["id"]

    assert client.delete(f"/items/{item_id}").status_code == 204
    assert client.get(f"/items/{item_id}").status_code == 404


def test_missing_item_returns_404(client):
    assert client.get("/items/999").status_code == 404


def test_empty_name_is_rejected(client):
    assert client.post("/items", json={"name": ""}).status_code == 422
