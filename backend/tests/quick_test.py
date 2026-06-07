"""Quick test to verify conftest approach."""
import os, sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["BACKEND_TOKEN"] = ""

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from pen_of_fate_core import database as db_module

test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

@event.listens_for(test_engine, "connect")
def set_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()

db_module.engine = test_engine

from pen_of_fate_core.database import Base
from pen_of_fate_core.models import Project
from pen_of_fate_core.main import app

Base.metadata.create_all(bind=test_engine)

TestSession = sessionmaker(bind=test_engine)
db_module.SessionLocal = TestSession

from fastapi.testclient import TestClient
from pen_of_fate_core.database import get_db

app.dependency_overrides[get_db] = lambda: TestSession()

with TestClient(app) as client:
    r = client.get("/api/health")
    print(f"Health: {r.status_code} {r.json()}")

    r = client.post("/api/projects", json={"name": "Test", "description": ""})
    print(f"Create: {r.status_code} {r.json()}")

    r = client.get("/api/projects")
    print(f"List: {r.status_code} {len(r.json())} projects")

    pid = r.json()[0]["id"]
    r = client.get(f"/api/projects/{pid}")
    print(f"Get: {r.status_code} {r.json()['name']}")

    r = client.get("/api/projects/nonexistent")
    print(f"404: {r.status_code}")

    print("ALL OK")
