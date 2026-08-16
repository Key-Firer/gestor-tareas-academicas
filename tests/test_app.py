import os
import tempfile

import pytest

from app import create_app


@pytest.fixture()
def client():
    db_fd, db_path = tempfile.mkstemp()
    app = create_app({"TESTING": True, "DATABASE": db_path})

    with app.test_client() as client:
        yield client

    os.close(db_fd)
    os.unlink(db_path)


def test_home_page_loads(client):
    response = client.get("/")

    assert response.status_code == 200
    assert "Control de tareas académicas" in response.data.decode("utf-8")


def test_create_task(client):
    response = client.post(
        "/tasks/new",
        data={
            "title": "Proyecto final",
            "subject": "Programacion III",
            "due_date": "2026-08-30",
            "priority": "Alta",
            "status": "Pendiente",
            "notes": "Preparar documentacion y pruebas.",
        },
        follow_redirects=True,
    )

    assert response.status_code == 200
    assert b"Proyecto final" in response.data


def test_reject_empty_title(client):
    response = client.post(
        "/tasks/new",
        data={
            "title": "",
            "subject": "Programacion III",
            "due_date": "2026-08-30",
            "priority": "Alta",
            "status": "Pendiente",
            "notes": "",
        },
        follow_redirects=True,
    )

    assert "El título es obligatorio" in response.data.decode("utf-8")


def test_complete_task(client):
    client.post(
        "/tasks/new",
        data={
            "title": "Estudiar Scrum",
            "subject": "Programacion III",
            "due_date": "2026-08-20",
            "priority": "Media",
            "status": "Pendiente",
            "notes": "",
        },
    )

    response = client.post("/tasks/1/complete", follow_redirects=True)

    assert response.status_code == 200
    assert b"Completada" in response.data


def test_delete_task(client):
    client.post(
        "/tasks/new",
        data={
            "title": "Borrar prueba",
            "subject": "Calidad",
            "due_date": "2026-08-25",
            "priority": "Baja",
            "status": "Pendiente",
            "notes": "",
        },
    )

    response = client.post("/tasks/1/delete", follow_redirects=True)

    assert response.status_code == 200
    assert b"Borrar prueba" not in response.data
