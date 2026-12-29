from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from database import Base, engine
from database import get_db
from main import app
import models

SQLALCHEMY_DB_URL = "postgresql://postgres:ahmad%40512@localhost:5432/short_urls_test"

engine = create_engine(SQLALCHEMY_DB_URL)

Base.metadata.create_all(bind=engine)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_shorten_url():
    response = client.post(
        "/shorten",
        params={"data": "https://google.com"}
    )

    assert response.status_code == 201
    assert response.json()["url"] == "https://google.com"

def test_get_original_url():
    response = client.get(
        "/original_url",
        params={"short_code": "TEST"}
    )