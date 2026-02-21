import asyncio
import sys
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.db import init_db, set_database_url
from app.main import app


@pytest.fixture
def client(tmp_path):
    db_file = tmp_path / f"test_{uuid.uuid4().hex}.db"
    set_database_url(f"sqlite+aiosqlite:///{db_file}")
    asyncio.run(init_db())
    with TestClient(app) as test_client:
        yield test_client
