import os
import tempfile
from typing import Tuple
from fastapi import UploadFile, HTTPException
import magic

# Supported file types and their MIME types
SUPPORTED_TYPES = {
    'application/pdf': 'pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document': 'docx',
    'application/msword': 'doc',
    'text/plain': 'txt',
    'application/rtf': 'rtf',
    'text/rtf': 'rtf',
    'application/vnd.oasis.opendocument.text': 'odt',
    'image/jpeg': 'jpg',
    'image/jpg': 'jpg',
    'image/png': 'png',
}

# Maximum file size: 10MB
MAX_FILE_SIZE = 10 * 1024 * 1024


async def validate_file(file: UploadFile) -> Tuple[str, int]:
    """
    Validate uploaded file type and size

    Args:
        file: Uploaded file from FastAPI

    Returns:
        Tuple of (file_type, file_size)

    Raises:
        HTTPException: If file is invalid
    """
    # Read file content
    content = await file.read()
    file_size = len(content)

    # Reset file pointer
    await file.seek(0)

    # Check file size
    if file_size == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty")

    if file_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File size exceeds maximum allowed size of {MAX_FILE_SIZE / 1024 / 1024}MB"
        )

    # Detect MIME type using magic
    mime_type = magic.from_buffer(content, mime=True)

    # Check if file type is supported
    if mime_type not in SUPPORTED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {mime_type}. Supported types: PDF, DOCX, DOC, TXT, RTF, ODT, JPG, PNG"
        )

    file_type = SUPPORTED_TYPES[mime_type]

    return file_type, file_size


async def save_temp_file(file: UploadFile) -> str:
    """
    Save uploaded file to temporary location

    Args:
        file: Uploaded file from FastAPI

    Returns:
        Path to temporary file
    """
    # Create temporary file
    suffix = f".{file.filename.split('.')[-1]}" if '.' in file.filename else ''
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=suffix)

    # Write content to temp file
    content = await file.read()
    temp_file.write(content)
    temp_file.close()

    # Reset file pointer
    await file.seek(0)

    return temp_file.name


def cleanup_temp_file(file_path: str) -> None:
    """
    Delete temporary file

    Args:
        file_path: Path to temporary file
    """
    try:
        if os.path.exists(file_path):
            os.unlink(file_path)
    except Exception:
        pass
