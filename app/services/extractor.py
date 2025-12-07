import re
from typing import Optional
from fastapi import HTTPException
import pdfplumber
import PyPDF2
from docx import Document
import pytesseract
from PIL import Image

# Make textract optional (for DOC/RTF/ODT support)
try:
    import textract
    TEXTRACT_AVAILABLE = True
except ImportError:
    TEXTRACT_AVAILABLE = False


class TextExtractor:
    """Extract text from various file formats"""

    @staticmethod
    def clean_text(text: str) -> str:
        """
        Clean and normalize extracted text

        Args:
            text: Raw extracted text

        Returns:
            Cleaned text
        """
        if not text:
            return ""

        # Remove non-UTF8 characters
        text = text.encode('utf-8', 'ignore').decode('utf-8')

        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)

        # Replace multiple line breaks with max 2
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)

        # Remove leading/trailing whitespace from each line
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(lines)

        # Remove empty lines at start and end
        text = text.strip()

        return text

    @staticmethod
    def extract_from_pdf(file_path: str) -> str:
        """
        Extract text from PDF file

        Args:
            file_path: Path to PDF file

        Returns:
            Extracted text

        Raises:
            HTTPException: If extraction fails
        """
        text = ""

        try:
            # Try pdfplumber first (better for complex PDFs)
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"

            # If pdfplumber didn't extract anything, try PyPDF2
            if not text.strip():
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to extract text from PDF: {str(e)}"
            )

        if not text.strip():
            raise HTTPException(
                status_code=422,
                detail="Could not extract text from PDF. The file might be scanned or encrypted."
            )

        return TextExtractor.clean_text(text)

    @staticmethod
    def extract_from_docx(file_path: str) -> str:
        """
        Extract text from DOCX file

        Args:
            file_path: Path to DOCX file

        Returns:
            Extracted text

        Raises:
            HTTPException: If extraction fails
        """
        try:
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])

            # Also extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += "\n" + cell.text

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to extract text from DOCX: {str(e)}"
            )

        if not text.strip():
            raise HTTPException(
                status_code=422,
                detail="Could not extract text from DOCX. The file might be empty or corrupted."
            )

        return TextExtractor.clean_text(text)

    @staticmethod
    def extract_from_doc_rtf_odt(file_path: str, file_type: str) -> str:
        """
        Extract text from DOC, RTF, or ODT files using textract

        Args:
            file_path: Path to file
            file_type: Type of file (doc, rtf, odt)

        Returns:
            Extracted text

        Raises:
            HTTPException: If extraction fails or textract is not available
        """
        if not TEXTRACT_AVAILABLE:
            raise HTTPException(
                status_code=501,
                detail=f"{file_type.upper()} files are not supported. The 'textract' module is not installed. Supported formats: PDF, DOCX, TXT, JPG, PNG"
            )

        try:
            text = textract.process(file_path).decode('utf-8')
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to extract text from {file_type.upper()}: {str(e)}"
            )

        if not text.strip():
            raise HTTPException(
                status_code=422,
                detail=f"Could not extract text from {file_type.upper()}. The file might be empty or corrupted."
            )

        return TextExtractor.clean_text(text)

    @staticmethod
    def extract_from_txt(file_path: str) -> str:
        """
        Extract text from TXT file

        Args:
            file_path: Path to TXT file

        Returns:
            Extracted text

        Raises:
            HTTPException: If extraction fails
        """
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                text = file.read()
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to read TXT file: {str(e)}"
            )

        if not text.strip():
            raise HTTPException(
                status_code=422,
                detail="The TXT file is empty."
            )

        return TextExtractor.clean_text(text)

    @staticmethod
    def extract_from_image(file_path: str) -> str:
        """
        Extract text from image using OCR (Tesseract)

        Args:
            file_path: Path to image file

        Returns:
            Extracted text

        Raises:
            HTTPException: If extraction fails
        """
        try:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to perform OCR on image: {str(e)}"
            )

        if not text.strip():
            raise HTTPException(
                status_code=422,
                detail="Could not extract text from image. The image might not contain readable text."
            )

        return TextExtractor.clean_text(text)

    @staticmethod
    def extract_text(file_path: str, file_type: str) -> str:
        """
        Extract text from file based on file type

        Args:
            file_path: Path to file
            file_type: Type of file (pdf, docx, doc, txt, rtf, odt, jpg, png)

        Returns:
            Extracted text
        """
        extractors = {
            'pdf': TextExtractor.extract_from_pdf,
            'docx': TextExtractor.extract_from_docx,
            'doc': lambda path: TextExtractor.extract_from_doc_rtf_odt(path, 'doc'),
            'rtf': lambda path: TextExtractor.extract_from_doc_rtf_odt(path, 'rtf'),
            'odt': lambda path: TextExtractor.extract_from_doc_rtf_odt(path, 'odt'),
            'txt': TextExtractor.extract_from_txt,
            'jpg': TextExtractor.extract_from_image,
            'png': TextExtractor.extract_from_image,
        }

        extractor = extractors.get(file_type)
        if not extractor:
            raise HTTPException(
                status_code=400,
                detail=f"No extractor available for file type: {file_type}"
            )

        return extractor(file_path)
