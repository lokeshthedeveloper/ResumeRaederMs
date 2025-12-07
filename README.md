# CV Parser Microservice

A production-ready Python microservice built with FastAPI for parsing and extracting structured data from CV/Resume files.

## Features

- Parse CV/Resume files in multiple formats (PDF, DOCX, DOC, TXT, RTF, ODT, JPG, PNG)
- Extract structured data: name, email, phone, skills, experience, education
- OCR support for scanned documents and images
- RESTful API with comprehensive documentation
- CORS support for web integration
- Docker containerization
- Async I/O support
- Comprehensive error handling
- Production-ready logging

## Tech Stack

- **Framework**: FastAPI 0.109.0
- **Server**: Uvicorn (ASGI)
- **Python**: 3.10+
- **PDF Processing**: pdfplumber, PyPDF2
- **DOCX Processing**: python-docx
- **DOC/RTF Processing**: textract
- **OCR**: Tesseract, pytesseract
- **Image Processing**: Pillow

## Project Structure

```
ResumeRaederMs/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application & endpoints
│   ├── services/
│   │   ├── __init__.py
│   │   ├── extractor.py        # Text extraction from various formats
│   │   └── parser.py           # Parse text into structured data
│   ├── models/
│   │   ├── __init__.py
│   │   └── cv_response.py      # Pydantic response models
│   └── utils/
│       ├── __init__.py
│       └── file_utils.py       # File validation & utilities
├── requirements.txt
├── Dockerfile
├── .dockerignore
└── README.md
```

## Installation

### Local Setup

1. **Prerequisites**
   ```bash
   # Install Tesseract OCR (for image processing)
   # macOS
   brew install tesseract

   # Ubuntu/Debian
   sudo apt-get install tesseract-ocr tesseract-ocr-eng

   # Install textract dependencies (for DOC/RTF)
   # Ubuntu/Debian
   sudo apt-get install antiword unrtf poppler-utils

   # macOS
   brew install antiword unrtf poppler
   ```

2. **Clone & Install**
   ```bash
   cd ResumeRaederMs

   # Create virtual environment
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate

   # Install dependencies
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   # Development mode with auto-reload
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

   # Or run directly
   python -m app.main
   ```

### Docker Setup

1. **Build Docker image**
   ```bash
   docker build -t cv-parser-service .
   ```

2. **Run container**
   ```bash
   docker run -d -p 8000:8000 --name cv-parser cv-parser-service
   ```

3. **Check logs**
   ```bash
   docker logs -f cv-parser
   ```

## API Documentation

### Endpoints

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### POST /parse-cv

Parse CV/Resume file and extract structured data.

**Request:**
```bash
curl -X POST "http://localhost:8000/parse-cv" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/resume.pdf"
```

**Supported File Types:**
- PDF (.pdf)
- Microsoft Word (.docx, .doc)
- Rich Text Format (.rtf)
- Plain Text (.txt)
- OpenDocument Text (.odt)
- Images (.jpg, .png) - uses OCR

**Response (200 OK):**
```json
{
  "file_type": "pdf",
  "file_size": 24211,
  "raw_text": "John Doe\nSoftware Engineer\njohn.doe@email.com\n+1-555-123-4567\n\nExperience\nSoftware Engineer at Tech Corp\n2019-2023\n...",
  "parsed_data": {
    "name": "John Doe",
    "email": "john.doe@email.com",
    "phone": "+1-555-123-4567",
    "skills": ["Python", "Django", "React", "Docker", "Aws"],
    "experience": [
      "Software Engineer at Tech Corp 2019-2023",
      "Junior Developer at StartupXYZ 2017-2019"
    ],
    "education": [
      "B.Tech Computer Science - University Name - 2017"
    ]
  }
}
```

**Error Responses:**

- **400 Bad Request**: Invalid file type or size
  ```json
  {
    "error": "Unsupported file type: application/zip",
    "detail": "Supported types: PDF, DOCX, DOC, TXT, RTF, ODT, JPG, PNG"
  }
  ```

- **422 Unprocessable Entity**: Could not extract text
  ```json
  {
    "error": "Could not extract text from PDF. The file might be scanned or encrypted.",
    "detail": null
  }
  ```

- **500 Internal Server Error**: Processing error
  ```json
  {
    "error": "An unexpected error occurred while processing the file",
    "detail": "Error details..."
  }
  ```

### GET /health

Health check endpoint.

**Response:**
```json
{
  "status": "healthy"
}
```

## Usage Examples

### Python
```python
import requests

url = "http://localhost:8000/parse-cv"
files = {"file": open("resume.pdf", "rb")}

response = requests.post(url, files=files)
data = response.json()

print(f"Name: {data['parsed_data']['name']}")
print(f"Email: {data['parsed_data']['email']}")
print(f"Skills: {', '.join(data['parsed_data']['skills'])}")
```

### JavaScript (fetch)
```javascript
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const response = await fetch('http://localhost:8000/parse-cv', {
  method: 'POST',
  body: formData
});

const data = await response.json();
console.log('Parsed CV:', data);
```

### cURL
```bash
curl -X POST "http://localhost:8000/parse-cv" \
  -F "file=@resume.pdf" \
  | jq '.parsed_data'
```

## Configuration

### File Size Limits
Maximum file size: **10MB** (configurable in `app/utils/file_utils.py`)

### CORS Settings
CORS is enabled for all origins by default. For production, update `app/main.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourjobportal.com"],  # Specific origins
    allow_credentials=True,
    allow_methods=["POST"],
    allow_headers=["*"],
)
```

### Logging
Logs are written to stdout. Configure log level in `app/main.py`:

```python
logging.basicConfig(level=logging.INFO)  # Change to DEBUG for verbose logs
```

## Parsing Capabilities

### Extracted Fields

| Field | Description | Method |
|-------|-------------|--------|
| **name** | Candidate's full name | Heuristic (first meaningful line) |
| **email** | Email address | Regex pattern matching |
| **phone** | Phone number | Multiple format pattern matching |
| **skills** | Technical skills | Keyword matching (50+ skills) |
| **experience** | Work history entries | Section detection + date patterns |
| **education** | Educational qualifications | Section detection + degree keywords |

### Skill Keywords
The parser recognizes 50+ common technical skills including:
- Programming languages: Python, Java, JavaScript, C++, etc.
- Frameworks: React, Django, Flask, Spring, etc.
- Tools: Docker, Kubernetes, Git, AWS, etc.
- Databases: MySQL, PostgreSQL, MongoDB, etc.

Extend the skill list in `app/services/parser.py`.

## Development

### Adding New File Types

1. Add MIME type to `SUPPORTED_TYPES` in `app/utils/file_utils.py`
2. Create extraction method in `app/services/extractor.py`
3. Add extractor to the `extractors` dictionary

### Improving Parsing

Enhance parsing logic in `app/services/parser.py`:
- Add more skill keywords
- Improve name detection heuristics
- Refine section detection patterns
- Add custom field extractors

### Testing

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests (create tests/ directory first)
pytest tests/ -v
```

## Production Deployment

### Environment Variables
```bash
# .env file
PORT=8000
LOG_LEVEL=info
MAX_FILE_SIZE=10485760
```

### Docker Compose
```yaml
version: '3.8'
services:
  cv-parser:
    build: .
    ports:
      - "8000:8000"
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
```

### Scaling
- Deploy behind a load balancer (nginx, AWS ALB)
- Use container orchestration (Kubernetes, ECS)
- Consider Redis for caching parsed results
- Monitor with Prometheus + Grafana

## Limitations

- OCR accuracy depends on image quality
- Name extraction uses simple heuristics (may need improvement)
- Experience/education parsing works best with standard CV formats
- Skill matching is keyword-based (doesn't understand context)

## Troubleshooting

### Issue: Tesseract not found
```bash
# Install Tesseract OCR
brew install tesseract  # macOS
sudo apt-get install tesseract-ocr  # Ubuntu
```

### Issue: textract fails on DOC files
```bash
# Install antiword
brew install antiword  # macOS
sudo apt-get install antiword  # Ubuntu
```

### Issue: Docker build fails
```bash
# Clear Docker cache and rebuild
docker system prune -a
docker build --no-cache -t cv-parser-service .
```

## License

MIT License

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## Support

For issues and questions, please open an issue on the repository.
