"""骨架自检用例：健康检查、就绪探测、统一响应、TraceId、参数校验、业务 CRUD、鉴权。"""
from __future__ import annotations


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["code"] == 0
    assert body["data"]["status"] == "UP"
    assert "x-trace-id" in {k.lower() for k in resp.headers}


def test_ready(client):
    resp = client.get("/ready")
    assert resp.status_code == 200
    assert resp.json()["data"]["status"] == "READY"


def test_demo_crud_and_trace(client):
    created = client.post("/v1/demo", json={"name": " lighthouse ", "score": 999})
    assert created.status_code == 200
    data = created.json()["data"]
    assert data["name"] == "lighthouse"
    assert data["score"] == 100  # service 层钳制
    assert created.json()["trace_id"] == created.headers["X-Trace-Id"]

    got = client.get(f"/v1/demo/{data['id']}")
    assert got.json()["data"]["name"] == "lighthouse"

    missing = client.get("/v1/demo/9999")
    assert missing.json()["code"] == 40400


def test_validation_returns_unified_error(client):
    resp = client.post("/v1/demo", json={"name": "", "score": -1})
    assert resp.status_code == 400
    assert resp.json()["code"] == 40000


def test_i18n_error_message(client):
    resp = client.get("/v1/demo/9999", headers={"Accept-Language": "en-US"})
    assert resp.json()["message"] == "Resource not found"


def test_auth_anonymous_when_disabled(client):
    # 默认 app.auth.enabled=false，鉴权依赖放行返回 anonymous
    resp = client.get("/v1/demo/whoami")
    assert resp.status_code == 200
    assert resp.json()["data"] == "anonymous"
