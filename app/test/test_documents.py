from fastapi.testclient import TestClient
from models.user import User
from core.security import get_password_hash
import os

def test_upload_document(client: TestClient, db_session):
    hashed = get_password_hash("testpass")
    user = User(email="user@example.com", hashed_password=hashed, role="user")
    db_session.add(user)
    db_session.commit()
    
    login_resp = client.post("/api/v1/auth/login", data={"username": "user@example.com", "password": "testpass"})
    token = login_resp.json()["access_token"]
    
    files = {"file": ("test.pdf", b"test content", "application/pdf")}
    response = client.post(
        "/api/v1/documents/upload",
        files=files,
        headers={"Authorization": f"Bearer {token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["filename"] == "test.pdf"
    assert data["status"] == "pending"
    
    file_path = data["file_path"]
    if os.path.exists(file_path):
        os.remove(file_path)