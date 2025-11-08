from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv
import tempfile
from typing import List, Dict, Any
import json

from document_processor import DocumentProcessor
from compliance_analyzer import ComplianceAnalyzer

# Load environment variables
load_dotenv()

app = FastAPI(title="Document Compliance Analyzer", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize processors
document_processor = DocumentProcessor()
compliance_analyzer = ComplianceAnalyzer()

@app.get("/")
async def root():
    return {"message": "Document Compliance Analyzer API", "version": "1.0.0"}

@app.post("/upload")
async def analyze_compliance(
    government_doc: UploadFile = File(..., description="Government regulatory document"),
    company_doc: UploadFile = File(..., description="Company compliance document")
):
    """
    Upload and analyze two documents for compliance.
    
    Args:
        government_doc: Government regulatory document (PDF, DOCX, or TXT)
        company_doc: Company compliance document (PDF, DOCX, or TXT)
    
    Returns:
        JSON response with compliance analysis
    """
    try:
        # Validate file types
        allowed_extensions = ['.pdf', '.docx', '.txt']
        
        gov_ext = os.path.splitext(government_doc.filename)[1].lower()
        comp_ext = os.path.splitext(company_doc.filename)[1].lower()
        
        if gov_ext not in allowed_extensions or comp_ext not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"Unsupported file type. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Create temporary files
        with tempfile.NamedTemporaryFile(delete=False, suffix=gov_ext) as gov_temp:
            gov_content = await government_doc.read()
            gov_temp.write(gov_content)
            gov_temp_path = gov_temp.name
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=comp_ext) as comp_temp:
            comp_content = await company_doc.read()
            comp_temp.write(comp_content)
            comp_temp_path = comp_temp.name
        
        try:
            # Extract text from documents
            gov_text = document_processor.extract_text(gov_temp_path)
            comp_text = document_processor.extract_text(comp_temp_path)
            
            # Analyze compliance
            analysis_result = await compliance_analyzer.analyze_compliance(
                government_text=gov_text,
                company_text=comp_text,
                gov_filename=government_doc.filename,
                comp_filename=company_doc.filename
            )
            
            return analysis_result
            
        finally:
            # Clean up temporary files
            os.unlink(gov_temp_path)
            os.unlink(comp_temp_path)
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Document Compliance Analyzer"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
