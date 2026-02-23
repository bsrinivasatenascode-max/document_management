from fastapi.testclient import TestClient
from app.core.security import get_password_hash
from app.models.user import User

def test_register_and_login(client: TestClient, db_session):
    hashed = get_password_hash("testpass")
    user = User(email="test@example.com", hashed_password=hashed, role="user")
    db_session.add(user)
    db_session.commit()
    
    response = client.post("/api/v1/auth/login", data={
        "username": "test@example.com",
        "password": "testpass"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data