import json
import pytest
from flask import Flask
from app import create_app, db
from app.models import User, Post

@pytest.fixture
def app():
    """Create and configure a new app instance for each test."""
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
        "SECRET_KEY": "test-secret-key",
    })
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app: Flask):
    """A test client for the app."""
    return app.test_client()

def register(client, username="testuser", password="testpass"):
    return client.post(
        "/register",
        data=json.dumps({"username": username, "password": password}),
        content_type="application/json",
    )

def login(client, username="testuser", password="testpass"):
    return client.post(
        "/login",
        data=json.dumps({"username": username, "password": password}),
        content_type="application/json",
    )

def logout(client):
    return client.get("/logout")

def test_register_login_logout(client):
    # Register a new user
    resp = register(client)
    assert resp.status_code == 201
    data = resp.get_json()
    assert data["message"] == "User registered successfully"

    # Login with the new user
    resp = login(client)
    assert resp.status_code == 200
    data = resp.get_json()
    assert "access_token" in data
    token = data["access_token"]

    # Logout (just ensure endpoint works)
    resp = logout(client)
    assert resp.status_code == 200
    assert resp.get_json()["message"] == "Logged out"

def test_create_post_requires_authentication(client):
    # Attempt to create a post without logging in
    resp = client.post(
        "/posts",
        data=json.dumps({"title": "First Post", "content": "Hello World"}),
        content_type="application/json",
    )
    assert resp.status_code == 401
    assert resp.get_json()["message"] == "Missing Authorization Header"

def test_crud_operations(client):
    # Register and login
    register(client)
    login_resp = login(client)
    token = login_resp.get_json()["access_token"]
    auth_header = {"Authorization": f"Bearer {token}"}

    # Create a post
    create_resp = client.post(
        "/posts",
        headers=auth_header,
        data=json.dumps({"title": "First Post", "content": "Hello World"}),
        content_type="application/json",
    )
    assert create_resp.status_code == 201
    post_id = create_resp.get_json()["id"]

    # Read the post
    get_resp = client.get(f"/posts/{post_id}")
    assert get_resp.status_code == 200
    post_data = get_resp.get_json()
    assert post_data["title"] == "First Post"
    assert post_data["content"] == "Hello World"
    assert post_data["author"] == "testuser"

    # Update the post
    update_resp = client.put(
        f"/posts/{post_id}",
        headers=auth_header,
        data=json.dumps({"title": "Updated Title", "content": "Updated Content"}),
        content_type="application/json",
    )
    assert update_resp.status_code == 200
    updated = update_resp.get_json()
    assert updated["title"] == "Updated Title"
    assert updated["content"] == "Updated Content"

    # Delete the post
    delete_resp = client.delete(f"/posts/{post_id}", headers=auth_header)
    assert delete_resp.status_code == 200
    assert delete_resp.get_json()["message"] == "Post deleted"

    # Verify deletion
    get_again = client.get(f"/posts/{post_id}")
    assert get_again.status_code == 404
    assert get_again.get_json()["message"] == "Post not found"
