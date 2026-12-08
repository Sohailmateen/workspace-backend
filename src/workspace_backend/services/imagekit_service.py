from fastapi import HTTPException, UploadFile, status
from imagekitio import AsyncImageKit

from workspace_backend.core.config import settings

ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024  # 5 MB

imagekit = AsyncImageKit(private_key=settings.IMAGEKIT_PRIVATE_KEY)


async def upload_product_image(file: UploadFile) -> tuple[str, str]:
    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Only JPEG, PNG, and WebP images are allowed.",
        )

    file_bytes = await file.read()
    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail="Image size must not exceed 5 MB.",
        )

    response = await imagekit.files.upload(
        file=file_bytes,
        file_name=file.filename or "product-image.jpg",
        folder="/products",
    )
    return response.url, response.file_id