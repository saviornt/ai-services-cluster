def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "Backend Services running" in response.json()["status"]


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "mongo_logging" in data
    assert "redis_connected" in data


def test_gpu_status(client):
    response = client.get("/gpu/status")
    assert response.status_code == 200
    data = response.json()
    assert "available" in data
    assert "queue_length" in data
    assert "locked_by" in data


def test_chat_basic(client):
    payload = {"message": "Hello, this is a test.", "model": "llama3"}
    response = client.post("/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "session_id" in data
    assert data["tools_used"] == []
