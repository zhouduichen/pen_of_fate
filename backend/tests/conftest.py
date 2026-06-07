"""Test fixtures — temp-file SQLite for reliable multi-connection test isolation."""
import atexit
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["BACKEND_TOKEN"] = ""
os.environ["PEN_OF_FATE_TEST"] = "1"

from sqlalchemy import create_engine, event, text
from sqlalchemy.orm import sessionmaker

# Temp file: survives across connections, no threading issues
_db_fd, _db_path = tempfile.mkstemp(suffix=".sqlite")
os.close(_db_fd)


def _cleanup_db_file():
    """Dispose engine first, then remove temp file."""
    if hasattr(test_engine, "dispose"):
        try:
            test_engine.dispose()
        except Exception:
            pass
    if os.path.exists(_db_path):
        try:
            os.unlink(_db_path)
        except PermissionError:
            pass  # Windows: file may still be held, will be cleaned on reboot


atexit.register(_cleanup_db_file)

# Patch the database engine BEFORE model imports
from pen_of_fate_core import database as db_module

test_engine = create_engine(
    f"sqlite:///{_db_path}",
    connect_args={"check_same_thread": False},
)


@event.listens_for(test_engine, "connect")
def set_pragma(dbapi_connection, connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


db_module.engine = test_engine
# Patch SessionLocal so endpoints that use SessionLocal() directly get the test engine
TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False)
db_module.SessionLocal = TestingSessionLocal

# Now import models (they register on Base) and the app
from pen_of_fate_core.database import Base
from pen_of_fate_core.models import Project  # noqa: F401 — registers models on Base
from pen_of_fate_core.main import app

# Create all tables
Base.metadata.create_all(bind=test_engine)

import pytest
from fastapi.testclient import TestClient
from pen_of_fate_core.database import get_db


@pytest.fixture(autouse=True)
def _cleanup_db():
    """Delete all data before each test."""
    with test_engine.connect() as conn:
        conn.execute(text("PRAGMA foreign_keys=OFF"))
        for table in reversed(Base.metadata.sorted_tables):
            conn.execute(table.delete())
        conn.execute(text("PRAGMA foreign_keys=ON"))
        conn.commit()


@pytest.fixture
def client():
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture
def test_project():
    session = TestingSessionLocal()
    session.expire_on_commit = False
    project = Project(
        id=f"test-proj-{os.urandom(4).hex()}",
        name="测试项目",
        description="用于测试的项目",
        status="draft",
        current_stage="import",
    )
    session.add(project)
    session.commit()
    session.close()
    return project
