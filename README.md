# Document Compliance Analyzer

A Python-based web application that uses LangChain and OpenAI to analyze compliance between government regulatory documents and company compliance documents.

## Features

- **Multi-format Support**: Handles PDF, DOCX, and TXT documents
- **AI-Powered Analysis**: Uses LangChain with OpenAI GPT models for intelligent document comparison
- **Compliance Scoring**: Generates percentage-based compliance scores
- **Detailed Analysis**: Provides lists of compliant, non-compliant, and partially compliant points
- **Semantic Similarity**: Calculates document similarity using TF-IDF vectorization
- **RESTful API**: FastAPI-based backend with automatic documentation

## Requirements

- Python 3.8+
- OpenAI API key
- VS Code (recommended)

## Installation

1. **Clone or download the project files**

2. **Install dependencies**:
   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

3. **Set up environment variables**:
   - Copy `.env` file and add your OpenAI API key:
   \`\`\`
   OPENAI_API_KEY=your_openai_api_key_here
   \`\`\`

## Running the Application

### Option 1: Using Uvicorn (FastAPI)
\`\`\`bash
uvicorn main:app --reload
\`\`\`

### Option 2: Direct Python execution
\`\`\`bash
python main.py
\`\`\`

The API will be available at: `http://localhost:8000`

## API Documentation

Once running, visit `http://localhost:8000/docs` for interactive API documentation.

### Main Endpoint

**POST /upload**
- Upload two documents for compliance analysis
- **Parameters**:
  - `government_doc`: Government regulatory document (PDF/DOCX/TXT)
  - `company_doc`: Company compliance document (PDF/DOCX/TXT)

**Response Format**:
\`\`\`json
{
  "compliance_percentage": 75.5,
  "semantic_similarity": 68.2,
  "compliant_points": [
    {
      "requirement": "Companies must maintain records for 5 years",
      "explanation": "Document clearly states record retention policy"
    }
  ],
  "non_compliant_points": [
    {
      "requirement": "Annual compliance training required",
      "explanation": "No mention of training requirements found"
    }
  ],
  "partially_compliant_points": [
    {
      "requirement": "Risk assessment procedures must be documented",
      "explanation": "Procedures mentioned but lack detail"
    }
  ],
  "analysis_summary": "The company document shows good compliance...",
  "recommendations": [
    "Implement annual compliance training program",
    "Document detailed risk assessment procedures"
  ],
  "document_info": {
    "government_document": "regulation.pdf",
    "company_document": "policy.docx",
    "total_requirements_found": 12
  }
}
\`\`\`

## Usage in VS Code

1. **Open the project folder in VS Code**
2. **Install Python extension** (if not already installed)
3. **Select Python interpreter** (Ctrl+Shift+P → "Python: Select Interpreter")
4. **Open terminal** (Ctrl+`) and run:
   \`\`\`bash
   pip install -r requirements.txt
   uvicorn main:app --reload
   \`\`\`
5. **Test the API** using the interactive docs at `http://localhost:8000/docs`

## Testing the API

You can test the API using:

1. **Interactive Docs**: Visit `http://localhost:8000/docs`
2. **curl**: 
   \`\`\`bash
   curl -X POST "http://localhost:8000/upload" \
        -H "accept: application/json" \
        -H "Content-Type: multipart/form-data" \
        -F "government_doc=@regulation.pdf" \
        -F "company_doc=@policy.docx"
   \`\`\`
3. **Python requests**:
   \`\`\`python
   import requests
   
   files = {
       'government_doc': open('regulation.pdf', 'rb'),
       'company_doc': open('policy.docx', 'rb')
   }
   
   response = requests.post('http://localhost:8000/upload', files=files)
   print(response.json())
   \`\`\`

## Project Structure

\`\`\`
compliance-analyzer/
├── main.py                 # FastAPI application entry point
├── document_processor.py   # Document text extraction
├── compliance_analyzer.py  # LangChain-based compliance analysis
├── requirements.txt        # Python dependencies
├── .env                   # Environment variables
├── README.md              # This file
└── test_client.py         # Test client example
\`\`\`

## Configuration

### Environment Variables

- `OPENAI_API_KEY`: Your OpenAI API key (required)
- `LANGCHAIN_TRACING_V2`: Enable LangChain tracing (optional)
- `LANGCHAIN_API_KEY`: LangChain API key for tracing (optional)

### Model Configuration

The application uses `gpt-3.5-turbo` by default. You can modify the model in `compliance_analyzer.py`:

\`\`\`python
self.llm = ChatOpenAI(
    model="gpt-4",  # Change to gpt-4 for better accuracy
    temperature=0.1,
    openai_api_key=self.openai_api_key
)
\`\`\`

## Troubleshooting

### Common Issues

1. **"OPENAI_API_KEY not found"**
   - Ensure your `.env` file contains the correct API key
   - Verify the API key is valid and has sufficient credits

2. **"Unsupported file type"**
   - Only PDF, DOCX, and TXT files are supported
   - Check file extensions are correct

3. **"Analysis failed"**
   - Check document files are not corrupted
   - Ensure documents contain readable text
   - Verify OpenAI API is accessible

### Performance Tips

- For large documents, the analysis may take 30-60 seconds
- Consider using GPT-4 for more accurate analysis (higher cost)
- Ensure good internet connection for API calls

## License

This project is for educational and development purposes.
