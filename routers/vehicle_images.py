from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

import os
import uuid

import models
import schemas

from database import get_db
from settings import MEDIA_ROOT
from utils.auth import get_current_user
from utils.storage import delete_file_from_disk
from utils.validators import validate_upload_file


router = APIRouter(
    prefix="/api/vehicles",
    tags=["Vehicle Images"]
)


# ---------------------------------------------------------------------------
# Helper: Get Image
# ---------------------------------------------------------------------------
def _get_image_or_404(
    db: Session,
    image_id: int
) -> models.VehicleImage:

    image = (
        db.query(models.VehicleImage)
        .filter(
            models.VehicleImage.id == image_id
        )
        .first()
    )

    if not image:
        raise HTTPException(
            status_code=404,
            detail="Image not found."
        )

    return image



# ---------------------------------------------------------------------------
# 1. Upload Image
# ---------------------------------------------------------------------------
@router.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):

    try:

        # Validate file
        file_bytes = await validate_upload_file(file)


        # Create folder
        upload_folder = os.path.join(
            MEDIA_ROOT,
            "images"
        )

        os.makedirs(
            upload_folder,
            exist_ok=True
        )


        # Generate unique filename
        filename = f"{uuid.uuid4()}_{file.filename}"


        file_path = os.path.join(
            upload_folder,
            filename
        )


        # Save file
        with open(file_path, "wb") as f:
            f.write(file_bytes)



        # Save database
        image = models.VehicleImage(

            uuid=str(uuid.uuid4()),

            image_path=file_path,

            image_url=f"/media/images/{filename}",

            original_filename=file.filename,

            file_size=len(file_bytes),

            content_type=file.content_type,

            is_primary=False,

            uploaded_by_id=current_user.id
        )


        db.add(image)

        db.commit()

        db.refresh(image)



        return {
            "message": "Image uploaded successfully",
            "image_id": image.id,
            "filename": image.original_filename,
            "size": image.file_size
        }


    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Upload failed: {str(e)}"
        )



# ---------------------------------------------------------------------------
# 2. Get All Images
# ---------------------------------------------------------------------------
@router.get(
    "/images",
    response_model=schemas.VehicleImageListResponse
)
def get_vehicle_images(
    db: Session = Depends(get_db)
):

    images = (
        db.query(models.VehicleImage)
        .order_by(
            models.VehicleImage.is_primary.desc(),
            models.VehicleImage.created_at.desc()
        )
        .all()
    )


    return schemas.VehicleImageListResponse(
        count=len(images),
        results=images
    )



# ---------------------------------------------------------------------------
# 3. Delete Image
# ---------------------------------------------------------------------------
@router.delete(
    "/{image_id}",
    response_model=schemas.DeleteResponse
)
def delete_vehicle_image(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: models.User | None = Depends(get_current_user),
):

    image = _get_image_or_404(
        db,
        image_id
    )


    total_images = (
        db.query(models.VehicleImage)
        .count()
    )


    if total_images <= 1:

        raise HTTPException(
            status_code=400,
            detail="Cannot delete the only image available."
        )


    was_primary = image.is_primary

    disk_path = image.image_path


    db.delete(image)

    db.commit()



    if was_primary:

        next_image = (
            db.query(models.VehicleImage)
            .order_by(
                models.VehicleImage.created_at.desc()
            )
            .first()
        )


        if next_image:

            next_image.is_primary = True

            db.commit()



    delete_file_from_disk(disk_path)



    return schemas.DeleteResponse()



# ---------------------------------------------------------------------------
# 4. Set Primary Image
# ---------------------------------------------------------------------------
@router.patch(
    "/{image_id}/set-primary",
    response_model=schemas.SetPrimaryResponse
)
def set_primary_image(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: models.User | None = Depends(get_current_user),
):

    image = _get_image_or_404(
        db,
        image_id
    )


    if image.is_primary:

        return schemas.SetPrimaryResponse(
            message="This image is already set as primary.",
            data=image
        )


    try:

        # Remove old primary
        db.query(models.VehicleImage).filter(
            models.VehicleImage.is_primary.is_(True)
        ).update(
            {
                "is_primary": False
            }
        )


        # Set new primary
        image.is_primary = True


        db.commit()

        db.refresh(image)


    except Exception as exc:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Failed to update primary image: {exc}"
        )



    return schemas.SetPrimaryResponse(
        data=image
    )