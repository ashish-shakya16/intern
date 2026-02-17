# 🏗️ System Architecture

## High-Level Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER INTERACTION                          │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FRONTEND (index.html)                       │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │ File Upload  │  │   Loading    │  │   Results    │         │
│  │ (Drag/Drop)  │→ │  Animation   │→ │   Display    │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ POST /upload
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FLASK BACKEND (app.py)                       │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 1. File Validation                                        │  │
│  │    - Check file type (PDF/DOCX/TXT)                      │  │
│  │    - Check file size (<16MB)                             │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                   │
│                              ▼                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 2. Document Parsing                                       │  │
│  │    ┌────────────┐  ┌────────────┐  ┌────────────┐       │  │
│  │    │ PDF Parser │  │ DOCX Parser│  │ TXT Parser │       │  │
│  │    │(pdfplumber)│  │(python-docx│  │  (native)  │       │  │
│  │    │  +PyPDF2   │  │            │  │            │       │  │
│  │    └────────────┘  └────────────┘  └────────────┘       │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                   │
│                              ▼                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 3. Text Extraction                                        │  │
│  │    - Extract all text from document                      │  │
│  │    - Validate length (>100 chars)                        │  │
│  │    - Truncate if >30,000 chars                           │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                   │
│                              ▼                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 4. LLM Analysis Function                                 │  │
│  │    - Build structured prompt                             │  │
│  │    - Include anti-hallucination instructions             │  │
│  │    - Set temperature = 0.1                               │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ API Call
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     OPENAI GPT-4 TURBO                           │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ System Prompt: Financial analyst instructions            │  │
│  │ User Prompt: Transcript + JSON structure                 │  │
│  │ Temperature: 0.1 (factual)                               │  │
│  │ Response Format: JSON Object                             │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                   │
│                              ▼                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Structured JSON Response:                                │  │
│  │  - management_tone                                       │  │
│  │  - confidence_level                                      │  │
│  │  - tone_reasoning                                        │  │
│  │  - key_positives (array)                                 │  │
│  │  - key_concerns (array)                                  │  │
│  │  - forward_guidance (object)                             │  │
│  │  - capacity_utilization                                  │  │
│  │  - growth_initiatives (array)                            │  │
│  │  - data_quality_notes                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ JSON Response
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FLASK BACKEND (app.py)                       │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 5. Post-Processing                                        │  │
│  │    - Parse JSON response                                 │  │
│  │    - Add metadata (filename, length)                     │  │
│  │    - Clean up temporary files                            │  │
│  └──────────────────────────────────────────────────────────┘  │
│                              │                                   │
│                              ▼                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 6. Return Response                                        │  │
│  │    JSON with success=true + analysis                     │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ JSON Response
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                      FRONTEND (index.html)                       │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ 7. Display Results                                        │  │
│  │    - Hide loading animation                              │  │
│  │    - Parse JSON response                                 │  │
│  │    - Populate all result sections                        │  │
│  │    - Apply color coding (tone-based)                     │  │
│  │    - Show data quality notes if present                  │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                  USER SEES ANALYSIS RESULTS                      │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Example

### Input Document
```
"Q4 2025 Earnings Call - TechCorp

CEO: We delivered strong revenue of $127M, up 18% year-over-year.
However, we remain cautious given the uncertain macroeconomic environment..."
```

### Extracted Text (after parsing)
```
"Sample Earnings Call Transcript - TechCorp Q4 2025\n\nOperator: 
Good afternoon...\n\nSarah Johnson (CEO): Thank you...\n..."
```

### LLM Prompt (structured)
```
System: You are a financial analyst...

User: Analyze the following earnings call transcript and extract:
{
  "management_tone": "optimistic|cautious|neutral|pessimistic",
  "confidence_level": "high|medium|low",
  ...
}

Transcript:
[Full text here]
```

### LLM Response (JSON)
```json
{
  "management_tone": "cautious",
  "confidence_level": "medium",
  "tone_reasoning": "Management used phrases like 'remain cautious'...",
  "key_positives": [
    "Revenue of $127M, 18% YoY growth",
    "Operating margins improved to 22%",
    ...
  ],
  ...
}
```

### Frontend Display (HTML)
```
┌─────────────────────────────────────┐
│ Management Tone: Cautiously         │  [Yellow border]
│ Confidence: Medium                  │
│                                     │
│ Key Positives:                      │
│ ✓ Revenue of $127M, 18% YoY growth │  [Green background]
│ ✓ Operating margins improved...    │
│                                     │
│ Key Concerns:                       │
│ ⚠ Macroeconomic uncertainty...     │  [Red background]
└─────────────────────────────────────┘
```

---

## Error Handling Flow

```
User Upload
    │
    ├─> Invalid file type?
    │   └─> Show error: "Invalid file type. Allowed: PDF, DOCX, TXT"
    │
    ├─> File too large?
    │   └─> Show error: "File too large. Max 16MB"
    │
    ├─> Empty file?
    │   └─> Show error: "Document appears empty"
    │
    ├─> PDF parsing fails?
    │   └─> Try fallback (PyPDF2)
    │       └─> Still fails? → Show error with details
    │
    ├─> OpenAI API error?
    │   └─> Show error: "LLM Analysis failed: [details]"
    │
    └─> Success
        └─> Display results
```

---

## Deployment Architecture

```
┌──────────────────┐
│   GitHub Repo    │
│  (Source Code)   │
└────────┬─────────┘
         │
         │ git push
         ▼
┌──────────────────┐
│  Render/Railway  │
│  (Build Server)  │
│                  │
│  1. Clone repo   │
│  2. pip install  │
│  3. Start Gunicorn
└────────┬─────────┘
         │
         │ Deploy
         ▼
┌──────────────────┐         ┌──────────────────┐
│  Production      │         │  Environment     │
│  Web Server      │◄────────│  Variables       │
│  (Gunicorn)      │         │                  │
│                  │         │  OPENAI_API_KEY  │
│  Flask App       │         └──────────────────┘
└────────┬─────────┘
         │
         │ Public URL
         ▼
┌──────────────────┐
│   End Users      │
│  (Web Browser)   │
└──────────────────┘
```

---

## Component Responsibilities

### Frontend (index.html - 487 lines)
- **Responsibilities**:
  - File upload UI (drag-and-drop + browse)
  - Form validation (client-side)
  - Loading state management
  - Results rendering
  - Error message display
- **Technologies**: HTML5, CSS3, Vanilla JavaScript
- **No dependencies**: Self-contained

### Backend (app.py - 228 lines)
- **Responsibilities**:
  - HTTP request handling (Flask routes)
  - File upload processing
  - Document parsing (multi-format)
  - LLM prompt engineering
  - Response formatting
  - Error handling
- **Technologies**: Python 3.11, Flask 3.0
- **Key Functions**:
  - `allowed_file()`: Validate file type
  - `extract_text()`: Parse documents
  - `analyze_earnings_call()`: LLM analysis
  - `upload_file()`: Main endpoint

### OpenAI Integration
- **Model**: GPT-4 Turbo Preview
- **Temperature**: 0.1 (factual)
- **Max Tokens**: Default (automatically managed)
- **Response Format**: JSON object
- **Cost**: ~$0.03-0.10 per analysis

---

## Security Considerations

```
┌─────────────────────────────────────┐
│ Security Measures Implemented        │
├─────────────────────────────────────┤
│ 1. File Type Validation             │
│    → Only PDF/DOCX/TXT allowed      │
│                                     │
│ 2. File Size Limits                 │
│    → Max 16MB per upload            │
│                                     │
│ 3. Immediate File Deletion          │
│    → Files removed after processing │
│                                     │
│ 4. Environment Variables            │
│    → API keys never in code         │
│                                     │
│ 5. No User Data Storage             │
│    → Stateless processing           │
│                                     │
│ 6. Secure Filename Handling         │
│    → werkzeug.secure_filename()     │
│                                     │
│ 7. HTTPS on Production              │
│    → Render provides SSL            │
└─────────────────────────────────────┘
```

---

## Performance Optimization

```
┌─────────────────────────────────────┐
│ Performance Strategy                │
├─────────────────────────────────────┤
│ 1. Multi-Parser Fallback            │
│    → pdfplumber → PyPDF2            │
│                                     │
│ 2. Text Truncation                  │
│    → Limit to 30K chars for LLM     │
│                                     │
│ 3. Low Temperature                  │
│    → Faster, more deterministic     │
│                                     │
│ 4. Structured JSON Output           │
│    → Easier parsing, no regex       │
│                                     │
│ 5. Minimal Frontend JS              │
│    → No framework overhead          │
│                                     │
│ 6. Production WSGI Server           │
│    → Gunicorn for concurrency       │
└─────────────────────────────────────┘
```

---

## Scalability Considerations

### Current State (v1.0)
- Single-instance deployment
- Synchronous processing
- No database
- No caching

### Future Enhancements
```
┌─────────────────────────────────────┐
│ Potential Scaling Improvements      │
├─────────────────────────────────────┤
│ 1. Background Job Queue             │
│    → Celery + Redis for async       │
│                                     │
│ 2. Database for History             │
│    → PostgreSQL for past analyses   │
│                                     │
│ 3. Caching Layer                    │
│    → Redis for repeated docs        │
│                                     │
│ 4. Load Balancing                   │
│    → Multiple instances             │
│                                     │
│ 5. CDN for Static Assets            │
│    → CloudFlare for HTML/CSS/JS     │
│                                     │
│ 6. Rate Limiting                    │
│    → Prevent API abuse              │
└─────────────────────────────────────┘
```

---

## Testing Strategy

### Manual Testing Checklist
```
✅ File Upload
   - PDF upload works
   - DOCX upload works
   - TXT upload works
   - Invalid file rejected
   - Large file rejected

✅ Document Processing
   - Text extraction works
   - Handles multi-page PDFs
   - Handles formatted DOCX
   - Handles plain TXT

✅ LLM Analysis
   - Returns all 8 sections
   - Tone assessment accurate
   - Positives extracted
   - Concerns extracted
   - Guidance parsed
   - Missing data marked

✅ UI/UX
   - Loading animation shows
   - Results display correctly
   - Colors applied properly
   - Error messages clear
   - Mobile responsive

✅ Deployment
   - Health check works
   - Environment vars load
   - Production server runs
   - Public URL accessible
```

---

This architecture ensures:
- ✅ **Reliability**: Multi-level error handling
- ✅ **Usability**: Clear UI/UX flow
- ✅ **Quality**: Structured, validated output
- ✅ **Security**: No data persistence, secure uploads
- ✅ **Scalability**: Foundation for future enhancements
