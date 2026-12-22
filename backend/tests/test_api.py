"""
Automated Unit & API Tests for Apex Sports Club Backend
Used in CI/CD Pipeline (GitHub Actions Stage 2: Automated Tests)
"""
from unittest.mock import MagicMock, patch
import pytest
from bson.objectid import ObjectId

import app as backend_app


@pytest.fixture
def client():
    backend_app.app.config["TESTING"] = True
    with backend_app.app.test_client() as test_client:
        yield test_client


def test_health_endpoint_disconnected(client):
    with patch("app.get_db", return_value=None):
        res = client.get("/health")
        assert res.status_code == 200
        data = res.get_json()
        assert data["status"] == "healthy"
        assert data["service"] == "apex-sports-club-backend"
        assert data["database"] == "disconnected"


def test_get_players_standby_when_db_unavailable(client):
    with patch("app.get_db", return_value=None):
        res = client.get("/api/players")
        assert res.status_code == 200
        data = res.get_json()
        assert data["status"] == "standby"
        assert data["players"] == []


def test_add_player_validation_error(client):
    fake_db = MagicMock()
    with patch("app.get_db", return_value=fake_db):
        res = client.post("/api/players", json={"name": ""})
        assert res.status_code == 400
        data = res.get_json()
        assert data["status"] == "error"


def test_add_and_delete_player_success(client):
    fake_id = ObjectId()
    fake_col = MagicMock()
    fake_col.insert_one.return_value = MagicMock(inserted_id=fake_id)
    fake_col.delete_one.return_value = MagicMock(deleted_count=1)
    fake_db = {"players": fake_col}

    with patch("app.get_db", return_value=fake_db):
        create_res = client.post("/api/players", json={
            "name": "Test Player",
            "email": "test.player@sports.org",
            "sport": "Cricket",
            "skill_level": "Advanced",
            "slot": "Evening",
            "notes": "CI test",
        })
        assert create_res.status_code == 201
        created = create_res.get_json()
        assert created["status"] == "success"
        assert created["inserted_id"] == str(fake_id)

        del_res = client.delete(f"/api/players/{fake_id}")
        assert del_res.status_code == 200
        assert del_res.get_json()["status"] == "success"
