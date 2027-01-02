"""pytest 公共夹具：使用 TestClient 直接测 FastAPI app，无需起端口。"""
from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from lighthouse.launcher.main import app


@pytest.fixture()
def client() -> TestClient:
    with TestClient(app) as c:
        yield c
