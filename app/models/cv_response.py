from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any


class ParsedData(BaseModel):
    """Structured data extracted from CV with dynamic sections"""
    name: Optional[str] = Field(None, description="Full name of the candidate")
    email: Optional[str] = Field(None, description="Email address")
    phone: Optional[str] = Field(None, description="Phone number")
    sections: Dict[str, Any] = Field(default_factory=dict, description="CV sections with heading as key and content as value")

    class Config:
        # Allow arbitrary types for flexible content
        arbitrary_types_allowed = True


class CVResponse(BaseModel):
    """Complete CV parsing response"""
    file_type: str = Field(..., description="Type of file (pdf, docx, etc.)")
    file_size: int = Field(..., description="File size in bytes")
    raw_text: str = Field(..., description="Raw extracted text from the CV")
    parsed_data: ParsedData = Field(..., description="Structured parsed data")


class ErrorResponse(BaseModel):
    """Error response model"""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
