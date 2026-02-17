# 📊 Research Portal - Earnings Call Analyzer

An AI-powered research tool for analyzing earnings call transcripts and management commentary. Built with Python, Flask, and OpenAI GPT-4.

## 🎯 Features

**Earnings Call Analysis Tool** extracts structured insights from transcripts:
- **Management Sentiment**: Tone (optimistic/cautious/neutral/pessimistic) and confidence level
- **Key Positives**: 3-5 positive points mentioned by management
- **Key Concerns**: 3-5 challenges or concerns discussed
- **Forward Guidance**: Revenue, margin, CapEx, and other outlook statements
- **Capacity Utilization**: Trends and mentions about capacity
- **Growth Initiatives**: 2-3 new growth initiatives described

## 🧠 Judgment Calls & Design Decisions

### 1. **Management Tone Assessment**
- **Approach**: LLM analyzes language patterns, specific phrases, and overall sentiment
- **Output**: Provides both classification and reasoning with supporting quotes
- **Why**: Combines quantitative (classification) with qualitative (reasoning) for analyst validation

### 2. **Handling Vague Guidance**
- **Approach**: When guidance is vague, it's quoted directly and marked as such
- **Why**: Preserves original context; analysts can interpret ambiguity themselves

### 3. **Avoiding Hallucination**
- **Strategy**: 
  - Explicit instruction to GPT-4 to only extract stated information
  - Low temperature (0.1) for factual extraction
  - Structured JSON output format
  - Required to mark missing data as "Not mentioned"
- **Why**: Reliability > completeness for analyst-grade tools

### 4. **Missing Sections**
- **Approach**: Each field can show "Not mentioned" or "Unclear from transcript"
- **Output**: Data quality notes section highlights truncation or missing info
- **Why**: Transparency allows analysts to assess confidence in the analysis

### 5. **Multi-Year/Multi-Period Data**
- **Current**: Extracts all mentioned periods in guidance section
- **Future Enhancement**: Could add time-series parsing for comparative analysis

### 6. **Document Parsing**
- **PDF**: Uses pdfplumber (better for tables) with PyPDF2 fallback
- **DOCX**: python-docx for Word documents
- **TXT**: Direct text reading with error handling
- **Why**: Robust multi-format support for real-world document variety

## 🚀 Quick Start

### Local Development

1. **Clone and setup**:
```bash
cd a:\codes\intern
python -m venv venv
venv\Scripts\activate  # On Windows
pip install -r requirements.txt
```

2. **Configure OpenAI API**:
```bash
# Copy example env file
copy .env.example .env

# Edit .env and add your OpenAI API key
# OPENAI_API_KEY=sk-your-key-here
```

3. **Run the application**:
```bash
python app.py
```

4. **Open in browser**: http://localhost:5000

### Testing

Upload any earnings call transcript (PDF, DOCX, or TXT) and click "Analyze Document". The system will:
1. Extract text from your document
2. Send to GPT-4 for structured analysis
3. Display results in a clean, analyst-friendly format

## 📦 Deployment

### Deploy to Render (Free)

1. **Push to GitHub**:
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin <your-repo-url>
git push -u origin main
```

2. **Deploy on Render**:
   - Go to [render.com](https://render.com)
   - Create new Web Service
   - Connect your GitHub repository
   - Configure:
     - **Build Command**: `pip install -r requirements.txt`
     - **Start Command**: `gunicorn app:app`
     - **Environment Variables**: Add `OPENAI_API_KEY`
   - Click "Create Web Service"

3. **Alternative: Deploy to Vercel**:
```bash
pip install vercel
vercel
```

4. **Alternative: Deploy to Railway**:
   - Connect GitHub repo at [railway.app](https://railway.app)
   - Add `OPENAI_API_KEY` environment variable
   - Deploy automatically

### Environment Variables Required

- `OPENAI_API_KEY`: Your OpenAI API key ([get one here](https://platform.openai.com/api-keys))

## 🗂️ Project Structure

```
intern/
├── app.py                 # Main Flask application with LLM logic
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html        # Frontend UI
├── uploads/              # Temporary file storage
├── .env.example          # Environment variables template
├── .gitignore           # Git ignore rules
└── README.md            # This file
```

## 🔧 Technical Stack

- **Backend**: Python 3.9+, Flask
- **AI/LLM**: OpenAI GPT-4 Turbo
- **Document Parsing**: 
  - PDFs: pdfplumber + PyPDF2
  - DOCX: python-docx
  - TXT: Native Python
- **Frontend**: HTML, CSS, Vanilla JavaScript
- **Deployment**: Gunicorn (production server)

## 📊 Sample Output Structure

```json
{
  "management_tone": "cautious",
  "confidence_level": "medium",
  "tone_reasoning": "Management used phrases like 'uncertain environment' and 'taking measured approach'",
  "key_positives": [
    "Strong Q4 revenue growth of 15% YoY",
    "Successful launch of new product line in Asia",
    "Improved operating margins by 200bps"
  ],
  "key_concerns": [
    "Supply chain constraints expected to continue",
    "Rising input costs affecting margins",
    "Competitive pressure in European markets"
  ],
  "forward_guidance": {
    "revenue": "Expect FY2026 revenue of $500-520M (10-14% growth)",
    "margin": "Operating margin target of 18-20%",
    "capex": "Capital expenditure of ~$50M for facility expansion",
    "other": "Dividend increase of 5% announced"
  },
  "capacity_utilization": "Currently at 85% utilization, targeting 90% by Q2",
  "growth_initiatives": [
    "Expanding into Southeast Asian markets with 3 new distribution centers",
    "Launching AI-powered product recommendations in Q2",
    "Strategic partnership with major retailer announced"
  ]
}
```

## ⚡ Limitations & Known Issues

### Free Tier Limitations
- **File Size**: 16MB max (configurable in app.py)
- **Processing Time**: 30-60 seconds per document (GPT-4 API latency)
- **Concurrent Users**: May be limited by free hosting tier

### Document Limitations
- Very long documents (>30,000 chars) are truncated to fit GPT-4 context window
- Complex PDF tables may not parse perfectly
- Scanned PDFs (images) require OCR preprocessing (not included)

### LLM Limitations
- Analysis quality depends on OpenAI API availability
- Small risk of misinterpretation on ambiguous statements
- Costs ~$0.03-0.10 per analysis depending on document length

## 🔐 Security Notes

- Uploaded files are deleted immediately after processing
- No user data is stored permanently
- API keys should never be committed to the repository

## 📝 License

This is an internal research tool built for evaluation purposes.

## 🤝 Support

For issues or questions, please check the code comments in `app.py` which explain key design decisions.
