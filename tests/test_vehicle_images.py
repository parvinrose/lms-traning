"""
Unit tests for the Vehicle Image Management module.

Run with:  pytest -v
Uses an isolated in-memory SQLite DB (via override) so it does not touch
your real MySQL database.
"""

import io
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import models
from database import Base, get_db
from main import app

# ---------------- Isolated test DB (SQLite in-memory) ----------------
TEST_DB_URL = "sqlite:///./test_vehicle_images.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    db.add(models.Vehicle(id=1, name="Toyota Innova"))
    db.commit()
    db.close()
    yield
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("test_vehicle_images.db"):
        os.remove("test_vehicle_images.db")


def make_test_image_bytes(fmt="JPEG"):
    img = Image.new("RGB", (100, 100), color="red")
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    buf.seek(0)
    return buf


def test_upload_single_image_becomes_primary():
    img = make_test_image_bytes()
    response = client.post(
        "/api/vehicles/1/images",
        files={"files": ("car1.jpg", img, "image/jpeg")},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["results"][0]["is_primary"] is True


def test_upload_second_image_not_primary_by_default():
    img = make_test_image_bytes()
    response = client.post(
        "/api/vehicles/1/images",
        files={"files": ("car2.jpg", img, "image/jpeg")},
    )
    assert response.status_code == 201
    assert response.json()["results"][0]["is_primary"] is False


def test_reject_invalid_extension():
    fake_file = io.BytesIO(b"not a real image")
    response = client.post(
        "/api/vehicles/1/images",
        files={"files": ("malware.exe", fake_file, "application/octet-stream")},
    )
    assert response.status_code == 400
    assert "Unsupported file format" in response.json()["detail"]


def test_reject_oversized_file(monkeypatch):
    import settings

    monkeypatch.setattr(settings, "MAX_IMAGE_SIZE_BYTES", 100)  # 100 bytes limit
    import utils.validators as validators

    monkeypatch.setattr(validators, "MAX_IMAGE_SIZE_BYTES", 100)

    img = make_test_image_bytes()
    response = client.post(
        "/api/vehicles/1/images",
        files={"files": ("big.jpg", img, "image/jpeg")},
    )
    assert response.status_code == 400
    assert "exceeds the maximum" in response.json()["detail"]


def test_get_vehicle_images_list():
    response = client.get("/api/vehicles/1/images")
    assert response.status_code == 200
    body = response.json()
    assert body["count"] >= 2


def test_set_primary_image_unsets_previous():
    images = client.get("/api/vehicles/1/images").json()["results"]
    non_primary = next(img for img in images if not img["is_primary"])

    response = client.patch(f"/api/vehicles/1/images/{non_primary['id']}/set-primary")
    assert response.status_code == 200
    assert response.json()["data"]["is_primary"] is True

    images_after = client.get("/api/vehicles/1/images").json()["results"]
    primary_images = [img for img in images_after if img["is_primary"]]
    assert len(primary_images) == 1
    assert primary_images[0]["id"] == non_primary["id"]


def test_cannot_delete_only_remaining_image():
    images = client.get("/api/vehicles/1/images").json()["results"]
    # delete all but one
    for img in images[:-1]:
        client.delete(f"/api/vehicles/1/images/{img['id']}")

    last_image = client.get("/api/vehicles/1/images").json()["results"][0]
    response = client.delete(f"/api/vehicles/1/images/{last_image['id']}")
    assert response.status_code == 400
    assert "only image" in response.json()["detail"]


def test_delete_nonexistent_image_returns_404():
    response = client.delete("/api/vehicles/1/images/99999")
    assert response.status_code == 404


def test_vehicle_not_found_returns_404():
    response = client.get("/api/vehicles/9999/images")
    assert response.status_code == 404
