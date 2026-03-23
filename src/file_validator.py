"""
File validation utilities for uploaded images.
"""
import logging
from pathlib import Path
from typing import Tuple, Optional
from PIL import Image

logger = logging.getLogger(__name__)

# Try to import python-magic, but make it optional
try:
    import magic
    MAGIC_AVAILABLE = True
except (ImportError, OSError) as e:
    MAGIC_AVAILABLE = False
    logger.warning(f"python-magic not available: {str(e)}. MIME type validation will be skipped.")

# Configuration
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16 MB
ALLOWED_MIME_TYPES = {
    'image/jpeg',
    'image/png',
    'image/gif'
}
ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif'}
MAX_IMAGE_DIMENSION = 10000  # 10000x10000 pixels max


class FileValidationError(Exception):
    """Raised when file validation fails."""
    pass


def validate_file_size(file_size: int) -> None:
    """
    Validate file size.

    Args:
        file_size: Size of file in bytes

    Raises:
        FileValidationError: If file is too large
    """
    if file_size > MAX_FILE_SIZE:
        size_mb = file_size / (1024 * 1024)
        max_mb = MAX_FILE_SIZE / (1024 * 1024)
        raise FileValidationError(
            f"文件太大（{size_mb:.1f}MB）。最大允许 {max_mb}MB"
        )
    logger.debug(f"File size validation passed: {file_size} bytes")


def validate_file_extension(filename: str) -> None:
    """
    Validate file extension.

    Args:
        filename: Name of the file

    Raises:
        FileValidationError: If extension is not allowed
    """
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise FileValidationError(
            f"不支持的文件类型：{ext}。支持的类型：{', '.join(ALLOWED_EXTENSIONS)}"
        )
    logger.debug(f"File extension validation passed: {ext}")


def validate_mime_type(file_path: str) -> Optional[str]:
    """
    Validate MIME type by reading file content (if python-magic is available).

    Args:
        file_path: Path to the file

    Returns:
        Detected MIME type, or None if magic is not available

    Raises:
        FileValidationError: If MIME type is not allowed
    """
    if not MAGIC_AVAILABLE:
        logger.debug("MIME type validation skipped (python-magic not available)")
        return None

    try:
        mime = magic.Magic(mime=True)
        detected_mime = mime.from_file(file_path)

        if detected_mime not in ALLOWED_MIME_TYPES:
            raise FileValidationError(
                f"不支持的文件类型：{detected_mime}。这可能不是有效的图片文件。"
            )

        logger.debug(f"MIME type validation passed: {detected_mime}")
        return detected_mime

    except Exception as e:
        logger.error(f"MIME type validation failed: {str(e)}")
        raise FileValidationError(f"无法验证文件类型：{str(e)}")


def validate_image_content(file_path: str) -> Tuple[int, int]:
    """
    Validate image content and dimensions.

    Args:
        file_path: Path to the image file

    Returns:
        Tuple of (width, height)

    Raises:
        FileValidationError: If image is invalid or too large
    """
    try:
        with Image.open(file_path) as img:
            width, height = img.size

            # Check dimensions
            if width > MAX_IMAGE_DIMENSION or height > MAX_IMAGE_DIMENSION:
                raise FileValidationError(
                    f"图片尺寸过大（{width}x{height}）。"
                    f"最大允许 {MAX_IMAGE_DIMENSION}x{MAX_IMAGE_DIMENSION} 像素"
                )

            # Verify image can be loaded (detects corrupted files)
            img.verify()

            logger.debug(f"Image validation passed: {width}x{height}, format={img.format}")
            return width, height

    except FileValidationError:
        raise
    except Exception as e:
        logger.error(f"Image validation failed: {str(e)}")
        raise FileValidationError(f"无效的图片文件：{str(e)}")


def validate_uploaded_file(file_path: str, original_filename: str) -> dict:
    """
    Perform complete validation on an uploaded file.

    Args:
        file_path: Path to the saved file
        original_filename: Original filename from upload

    Returns:
        Dict with validation results

    Raises:
        FileValidationError: If any validation fails
    """
    logger.info(f"Validating file: {original_filename}")

    # Get file size
    file_size = Path(file_path).stat().st_size

    # Run all validations
    validate_file_size(file_size)
    validate_file_extension(original_filename)
    mime_type = validate_mime_type(file_path)  # Optional, returns None if not available
    width, height = validate_image_content(file_path)

    result = {
        'valid': True,
        'file_size': file_size,
        'mime_type': mime_type,
        'dimensions': (width, height)
    }

    logger.info(f"File validation successful: {original_filename}")
    return result
