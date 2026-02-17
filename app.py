import os
import json
from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from openai import OpenAI
import PyPDF2
from docx import Document
import pdfplumber

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'txt', 'pdf', 'docx'}

# Initialize OpenAI client (lazy initialization to allow import without API key)
def get_openai_client():
    """Get or create OpenAI client"""
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable is not set")
    return OpenAI(api_key=api_key)


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def extract_text_from_pdf(filepath):
    """Extract text from PDF using pdfplumber for better table handling"""
    text = ""
    try:
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        # Fallback to PyPDF2
        try:
            with open(filepath, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as fallback_error:
            raise Exception(f"Failed to extract PDF: {str(e)}, Fallback error: {str(fallback_error)}")
    
    return text.strip()


def extract_text_from_docx(filepath):
    """Extract text from DOCX file"""
    doc = Document(filepath)
    text = ""
    for paragraph in doc.paragraphs:
        text += paragraph.text + "\n"
    return text.strip()


def extract_text_from_txt(filepath):
    """Extract text from TXT file"""
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
        return file.read()


def extract_text(filepath, filename):
    """Extract text based on file type"""
    ext = filename.rsplit('.', 1)[1].lower()
    
    if ext == 'pdf':
        return extract_text_from_pdf(filepath)
    elif ext == 'docx':
        return extract_text_from_docx(filepath)
    elif ext == 'txt':
        return extract_text_from_txt(filepath)
    else:
        raise ValueError(f"Unsupported file type: {ext}")


def analyze_earnings_call(transcript_text):
    """
    Analyze earnings call transcript using OpenAI GPT-4
    
    This function makes strategic decisions about:
    1. How to assess management tone - by analyzing language patterns, specific phrases, and overall sentiment
    2. Handling vague guidance - by noting uncertainty and providing context
    3. Avoiding hallucination - by using direct quotes and explicitly marking missing data
    4. Handling missing sections - by clearly indicating what's not available
    """
    
    # Truncate if too long (GPT-4 has token limits)
    max_chars = 30000
    if len(transcript_text) > max_chars:
        transcript_text = transcript_text[:max_chars] + "\n\n[Document truncated due to length]"
    
    system_prompt = """You are a financial analyst specializing in earnings call analysis. 
Your job is to extract structured, factual information from earnings call transcripts.

CRITICAL RULES:
- Only extract information explicitly stated in the transcript
- Use direct quotes when possible
- If information is missing or unclear, explicitly state "Not mentioned" or "Unclear from transcript"
- For sentiment/tone, base it on specific language used (e.g., "cautious" if management says "we remain cautious")
- Never invent numbers, metrics, or statements
- If guidance is vague, describe it as vague and quote what was said
- Distinguish between management statements and analyst questions"""

    user_prompt = f"""Analyze the following earnings call transcript and extract the following information in JSON format:

{{
  "management_tone": "optimistic|cautious|neutral|pessimistic",
  "confidence_level": "high|medium|low",
  "tone_reasoning": "Brief explanation with supporting quotes",
  "key_positives": ["list of 3-5 positive points mentioned", "use direct quotes or paraphrase accurately"],
  "key_concerns": ["list of 3-5 concerns/challenges mentioned", "use direct quotes or paraphrase accurately"],
  "forward_guidance": {{
    "revenue": "revenue outlook mentioned (or 'Not mentioned')",
    "margin": "margin outlook mentioned (or 'Not mentioned')",
    "capex": "capital expenditure outlook (or 'Not mentioned')",
    "other": "any other guidance provided"
  }},
  "capacity_utilization": "trends or mentions about capacity utilization (or 'Not mentioned')",
  "growth_initiatives": ["2-3 new growth initiatives described", "or indicate if none mentioned"],
  "data_quality_notes": "Any sections missing, unclear, or truncated"
}}

Transcript:
{transcript_text}

Remember: Only extract what's actually in the transcript. Mark missing information clearly."""

    try:
        client = get_openai_client()
        response = client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.1,  # Low temperature for factual extraction
            response_format={"type": "json_object"}
        )
        
        result = json.loads(response.choices[0].message.content)
        return result
    
    except Exception as e:
        raise Exception(f"LLM Analysis failed: {str(e)}")


@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and analysis"""
    
    # Check if file is present
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': f'Invalid file type. Allowed: {", ".join(ALLOWED_EXTENSIONS)}'}), 400
    
    try:
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract text
        transcript_text = extract_text(filepath, filename)
        
        if not transcript_text or len(transcript_text) < 100:
            return jsonify({'error': 'Document appears empty or too short for analysis'}), 400
        
        # Analyze with LLM
        analysis_result = analyze_earnings_call(transcript_text)
        
        # Clean up uploaded file
        os.remove(filepath)
        
        # Return analysis
        return jsonify({
            'success': True,
            'filename': filename,
            'document_length': len(transcript_text),
            'analysis': analysis_result
        })
    
    except Exception as e:
        # Clean up file if it exists
        if os.path.exists(filepath):
            os.remove(filepath)
        
        return jsonify({'error': str(e)}), 500


@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({'status': 'healthy', 'openai_configured': bool(os.getenv('OPENAI_API_KEY'))})


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
