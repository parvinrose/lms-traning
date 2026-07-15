import os
import uuid

from settings import MEDIA_URL_PREFIX, VEHICLE_IMAGE_DIR


def save_vehicle_image(vehicle_id: int, filename: str, file_bytes: bytes) -> tuple[str, str]:
    """
    Saves image bytes to disk under media/vehicle_images/<vehicle_id>/.
    Returns (absolute_disk_path, public_url).
    """
    ext = os.path.splitext(filename)[1].lower()
    unique_name = f"{uuid.uuid4().hex}{ext}"

    vehicle_dir = os.path.join(VEHICLE_IMAGE_DIR, str(vehicle_id))
    os.makedirs(vehicle_dir, exist_ok=True)

    disk_path = os.path.join(vehicle_dir, unique_name)
    with open(disk_path, "wb") as f:
        f.write(file_bytes)

    public_url = f"{MEDIA_URL_PREFIX}/vehicle_images/{vehicle_id}/{unique_name}"
    return disk_path, public_url


def delete_file_from_disk(disk_path: str) -> None:
    if disk_path and os.path.exists(disk_path):
        try:
            os.remove(disk_path)
        except OSError:
            pass
