def register_and_login(client, username="alice", email="alice@example.com", password="secret12"):
    client.post(
        "/api/auth/register",
        json={"email": email, "username": username, "password": password},
    )
    response = client.post("/api/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    return response.json()


def test_health(client):
    assert client.get("/api/health").json() == {"status": "ok"}


def test_register_login_and_crud_post(client):
    tokens = register_and_login(client)
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    create = client.post(
        "/api/posts",
        json={"title": "Hello", "content": "World", "service_type": "passport"},
        headers=headers,
    )
    assert create.status_code == 201
    post_id = create.json()["id"]

    listing = client.get("/api/posts", headers=headers)
    assert listing.status_code == 200
    assert listing.json()["total"] >= 1

    doc = client.post(
        f"/api/posts/{post_id}/documents",
        json={
            "doc_type": "passport_scan",
            "title": "Паспорт",
            "file_name": "pass.pdf",
        },
        headers=headers,
    )
    assert doc.status_code == 201

    delete = client.delete(f"/api/posts/{post_id}", headers=headers)
    assert delete.status_code == 204


def test_unauthorized_post_create(client):
    response = client.post("/api/posts", json={"title": "x", "content": "y"})
    assert response.status_code == 401


def test_post_status_and_filters(client):
    tokens = register_and_login(client, username="bob2", email="bob2@example.com")
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    create = client.post(
        "/api/posts",
        json={"title": "Test", "content": "Body", "service_type": "passport"},
        headers=headers,
    )
    post_id = create.json()["id"]
    assert create.json()["status"] == "new"

    patch = client.patch(f"/api/posts/{post_id}/status", json={"status": "done"}, headers=headers)
    assert patch.status_code == 200
    assert patch.json()["status"] == "done"

    filtered = client.get(
        "/api/posts",
        params={"status": "done", "service_type": "passport"},
        headers=headers,
    )
    assert filtered.json()["total"] >= 1


def test_list_posts_requires_auth(client):
    assert client.get("/api/posts").status_code == 401


def test_cannot_access_other_users_post(client):
    alice = register_and_login(client, username="alice1", email="alice1@example.com")
    bob = register_and_login(client, username="bob1", email="bob1@example.com")
    alice_headers = {"Authorization": f"Bearer {alice['access_token']}"}
    bob_headers = {"Authorization": f"Bearer {bob['access_token']}"}

    create = client.post(
        "/api/posts",
        json={"title": "Private", "content": "Secret", "service_type": "passport"},
        headers=alice_headers,
    )
    post_id = create.json()["id"]

    assert client.get(f"/api/posts/{post_id}", headers=bob_headers).status_code == 200
    delete_resp = client.delete(f"/api/posts/{post_id}", headers=bob_headers)
    assert delete_resp.status_code == 403
    assert delete_resp.json()["detail"] == "Нельзя удалить чужое обращение"
    all_listing = client.get("/api/posts", headers=bob_headers)
    assert any(item["id"] == post_id for item in all_listing.json()["items"])
    mine_listing = client.get("/api/posts", params={"mine_only": True}, headers=bob_headers)
    assert all(item["id"] != post_id for item in mine_listing.json()["items"])
