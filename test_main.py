import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

RUN_NEON_TESTS = os.getenv("RUN_NEON_TESTS") == "1"

if not RUN_NEON_TESTS:
    os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from database import Base, SQLALCHEMY_DATABASE_URL, engine as app_engine, get_db
from main import app


TEST_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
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


@pytest.fixture
def neon_client():
    app.dependency_overrides.pop(get_db, None)
    Base.metadata.create_all(bind=app_engine)
    test_client = TestClient(app)
    try:
        yield test_client
    finally:
        app.dependency_overrides[get_db] = override_get_db


def create_candidate_payload(**overrides):
    payload = {
        "name": "Alice Developer",
        "email": "alice@example.com",
        "role_applied_for": "Backend Engineer",
        "status": "Pending Review",
    }
    payload.update(overrides)
    return payload


def test_health_check():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_create_candidate():
    response = client.post("/candidates/", json=create_candidate_payload())

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "name": "Alice Developer",
        "email": "alice@example.com",
        "role_applied_for": "Backend Engineer",
        "status": "Pending Review",
    }


def test_reject_duplicate_email():
    client.post("/candidates/", json=create_candidate_payload())

    response = client.post("/candidates/", json=create_candidate_payload())

    assert response.status_code == 400
    assert response.json() == {"detail": "Email already registered"}


def test_read_candidates():
    client.post("/candidates/", json=create_candidate_payload())
    client.post(
        "/candidates/",
        json=create_candidate_payload(
            name="Bob Analyst",
            email="bob@example.com",
            role_applied_for="Data Analyst",
        ),
    )

    response = client.get("/candidates/?skip=0&limit=10")

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["email"] == "alice@example.com"
    assert response.json()[1]["email"] == "bob@example.com"


def test_read_candidate_by_id():
    create_response = client.post("/candidates/", json=create_candidate_payload())
    candidate_id = create_response.json()["id"]

    response = client.get(f"/candidates/{candidate_id}")

    assert response.status_code == 200
    assert response.json()["id"] == candidate_id
    assert response.json()["name"] == "Alice Developer"


def test_update_candidate():
    create_response = client.post("/candidates/", json=create_candidate_payload())
    candidate_id = create_response.json()["id"]

    response = client.put(
        f"/candidates/{candidate_id}",
        json={"status": "Interview Scheduled", "role_applied_for": "Senior Backend Engineer"},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "Interview Scheduled"
    assert response.json()["role_applied_for"] == "Senior Backend Engineer"
    assert response.json()["email"] == "alice@example.com"


def test_delete_candidate():
    create_response = client.post("/candidates/", json=create_candidate_payload())
    candidate_id = create_response.json()["id"]

    delete_response = client.delete(f"/candidates/{candidate_id}")
    get_response = client.get(f"/candidates/{candidate_id}")

    assert delete_response.status_code == 204
    assert delete_response.text == ""
    assert get_response.status_code == 404
    assert get_response.json() == {"detail": "Candidate not found"}


@pytest.mark.skipif(
    not RUN_NEON_TESTS or not SQLALCHEMY_DATABASE_URL.startswith("postgresql"),
    reason="Set RUN_NEON_TESTS=1 and provide a PostgreSQL DATABASE_URL in .env to run Neon integration tests.",
)
def test_create_candidate_in_neon(neon_client):
    unique_email = f"neon.test.{os.getpid()}@example.com"
    create_response = neon_client.post(
        "/candidates/",
        json=create_candidate_payload(
            name="Neon Candidate",
            email=unique_email,
            role_applied_for="Platform Engineer",
            status="Pending Review",
        ),
    )

    assert create_response.status_code == 201
    response_data = create_response.json()
    assert response_data["name"] == "Neon Candidate"
    assert response_data["email"] == unique_email
    assert response_data["role_applied_for"] == "Platform Engineer"

    delete_response = neon_client.delete(f"/candidates/{response_data['id']}")
    assert delete_response.status_code == 204
