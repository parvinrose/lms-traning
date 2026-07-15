import os

from fastapi import HTTPException, UploadFile
from PIL import Image, UnidentifiedImageError

from settings import (
    ALLOWED_IMAGE_EXTENSIONS,
    ALLOWED_IMAGE_MIME_TYPES,
    MAX_IMAGE_SIZE_BYTES,
    MAX_IMAGE_SIZE_MB,
)


def validate_extension(filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=(
                f"Unsupported file format '{ext}'. "
                f"Allowed formats: {', '.join(sorted(ALLOWED_IMAGE_EXTENSIONS))}"
            ),
        )
    return ext


def validate_mime_type(content_type: str) -> None:
    if content_type not in ALLOWED_IMAGE_MIME_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported content-type '{content_type}'.",
        )


def validate_size(file_bytes: bytes) -> None:
    if len(file_bytes) > MAX_IMAGE_SIZE_BYTES:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds the maximum allowed size of {MAX_IMAGE_SIZE_MB} MB.",
        )
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")


def validate_is_real_image(file_bytes: bytes) -> None:
    """Verify the file bytes are actually a valid, non-corrupt image."""
    try:
        from io import BytesIO

        img = Image.open(BytesIO(file_bytes))
        img.verify()
    except (UnidentifiedImageError, OSError):
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is not a valid image or is corrupted.",
        )


async def validate_upload_file(file: UploadFile) -> bytes:
    """Runs all validations and returns the raw file bytes if valid."""
    validate_extension(file.filename)
    validate_mime_type(file.content_type)

    file_bytes = await file.read()
    validate_size(file_bytes)
    validate_is_real_image(file_bytes)

    await file.seek(0)
    return file_bytes
