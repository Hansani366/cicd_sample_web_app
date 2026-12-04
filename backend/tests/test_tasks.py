"""Unit tests of the task API. The pipeline stops when one fails (FR-033)."""


def add(client, title="Write the pipeline"):
    response = client.post("/api/tasks", json={"title": title})
    assert response.status_code == 201
    return response.json()


def test_empty_list(client):
    # TC-007: no tasks gives an empty list
    assert client.get("/api/tasks").json() == []


def test_add_task(client):
    task = add(client, "  Install Docker Desktop  ")
    assert task["title"] == "Install Docker Desktop"
    assert task["is_done"] is False
    assert [t["id"] for t in client.get("/api/tasks").json()] == [task["id"]]


def test_title_is_required(client):
    assert client.post("/api/tasks", json={"title": "   "}).status_code == 422
    assert client.post("/api/tasks", json={}).status_code == 422


def test_title_max_200(client):
    assert client.post("/api/tasks", json={"title": "a" * 200}).status_code == 201
    assert client.post("/api/tasks", json={"title": "a" * 201}).status_code == 422


def test_edit_task(client):
    task = add(client)
    response = client.patch(f"/api/tasks/{task['id']}", json={"title": "Write the deploy job"})
    assert response.status_code == 200
    assert response.json()["title"] == "Write the deploy job"


def test_mark_done_and_undone(client):
    # TC-006: the done state is saved
    task = add(client)
    client.patch(f"/api/tasks/{task['id']}", json={"is_done": True})
    assert client.get("/api/tasks").json()[0]["is_done"] is True
    client.patch(f"/api/tasks/{task['id']}", json={"is_done": False})
    assert client.get("/api/tasks").json()[0]["is_done"] is False


def test_done_tasks_go_last(client):
    first = add(client, "First")
    add(client, "Second")
    client.patch(f"/api/tasks/{first['id']}", json={"is_done": True})
    titles = [t["title"] for t in client.get("/api/tasks").json()]
    assert titles == ["Second", "First"]


def test_delete_task(client):
    task = add(client)
    assert client.delete(f"/api/tasks/{task['id']}").status_code == 204
    assert client.get("/api/tasks").json() == []


def test_missing_task_is_404(client):
    assert client.patch("/api/tasks/999", json={"is_done": True}).status_code == 404
    assert client.delete("/api/tasks/999").status_code == 404
