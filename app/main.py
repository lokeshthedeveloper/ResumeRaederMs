import utils.http_session
import utils.transport
import utils.session
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.models import CVResponse, ErrorResponse
from app.services import TextExtractor, CVParser
from app.utils import validate_file, save_temp_file, cleanup_temp_file

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="CV Parser Microservice",
    description="REST API for parsing and extracting data from CV/Resume files",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration for job portal integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint - health check"""
    return {
        "service": "CV Parser Microservice",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


@app.post(
    "/parse-cv",
    response_model=CVResponse,
    responses={
        200: {"description": "Successfully parsed CV"},
        400: {"description": "Bad request - invalid file or unsupported type"},
        422: {"description": "Unprocessable entity - could not extract text"},
        500: {"description": "Internal server error"}
    }
)
async def parse_cv(file: UploadFile = File(..., description="CV/Resume file to parse")):
    """
    Parse CV/Resume file and extract structured data

    Accepts the following file formats:
    - PDF (.pdf)
    - Microsoft Word (.docx, .doc)
    - Rich Text Format (.rtf)
    - Plain Text (.txt)
    - OpenDocument Text (.odt)
    - Images (.jpg, .png) - uses OCR

    Returns structured JSON with:
    - Raw extracted text
    - Parsed fields: name, email, phone, skills, experience, education
    - File metadata
    """
    temp_file_path = None

    try:
        logger.info(f"Processing file: {file.filename}")

        # Validate file type and size
        file_type, file_size = await validate_file(file)
        logger.info(f"File validated: type={file_type}, size={file_size} bytes")

        # Save file temporarily
        temp_file_path = await save_temp_file(file)
        logger.info(f"File saved to temporary location: {temp_file_path}")

        # Extract text from file
        logger.info(f"Extracting text from {file_type} file...")
        raw_text = TextExtractor.extract_text(temp_file_path, file_type)
        logger.info(f"Text extracted successfully: {len(raw_text)} characters")

        # Parse extracted text using pyresparser with file path
        logger.info("Parsing extracted text...")
        parsed_data = CVParser.parse(raw_text, file_path=temp_file_path)
        logger.info("Parsing completed successfully")

        # Create response
        response = CVResponse(
            file_type=file_type,
            file_size=file_size,
            raw_text=raw_text,
            parsed_data=parsed_data
        )

        logger.info(f"Successfully processed file: {file.filename}")
        return response

    except HTTPException as e:
        logger.error(f"HTTP error processing file {file.filename}: {e.detail}")
        raise e

    except Exception as e:
        logger.error(f"Unexpected error processing file {file.filename}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred while processing the file: {str(e)}"
        )

    finally:
        # Clean up temporary file
        if temp_file_path:
            cleanup_temp_file(temp_file_path)
            logger.info(f"Cleaned up temporary file: {temp_file_path}")


@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Custom HTTP exception handler"""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail,
            detail=getattr(exc, 'detail', None)
        ).dict()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """General exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail=str(exc)
        ).dict()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
