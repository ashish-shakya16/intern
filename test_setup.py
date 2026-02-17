"""
Simple test script to verify the application setup
Run this before deploying to catch any issues early
"""

import sys
import os

def test_imports():
    """Test that all required packages are installed"""
    print("Testing imports...")
    try:
        import flask
        print("✓ Flask installed")
        import openai
        print("✓ OpenAI installed")
        import PyPDF2
        print("✓ PyPDF2 installed")
        import docx
        print("✓ python-docx installed")
        import pdfplumber
        print("✓ pdfplumber installed")
        from dotenv import load_dotenv
        print("✓ python-dotenv installed")
        return True
    except ImportError as e:
        print(f"✗ Import error: {e}")
        return False

def test_app_structure():
    """Test that the app can be imported"""
    print("\nTesting app structure...")
    try:
        from app import app, allowed_file
        print("✓ Flask app imported successfully")
        
        # Test file validation
        assert allowed_file('test.pdf') == True
        assert allowed_file('test.docx') == True
        assert allowed_file('test.txt') == True
        assert allowed_file('test.exe') == False
        print("✓ File validation working")
        
        return True
    except Exception as e:
        print(f"✗ App structure error: {e}")
        return False

def test_directories():
    """Test that required directories exist"""
    print("\nTesting directories...")
    try:
        assert os.path.exists('templates'), "templates/ directory missing"
        assert os.path.exists('templates/index.html'), "templates/index.html missing"
        assert os.path.exists('uploads'), "uploads/ directory missing"
        print("✓ Required directories exist")
        return True
    except AssertionError as e:
        print(f"✗ Directory error: {e}")
        return False

def test_env_config():
    """Test environment configuration"""
    print("\nTesting environment...")
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('OPENAI_API_KEY')
    if api_key and api_key != 'sk-your-api-key-here':
        print("✓ OpenAI API key configured")
        print(f"  Key starts with: {api_key[:10]}...")
    else:
        print("⚠ OpenAI API key not set (required for deployment)")
        print("  Create .env file and add: OPENAI_API_KEY=sk-your-key")
        return False
    
    return True

def test_routes():
    """Test that Flask routes are defined"""
    print("\nTesting routes...")
    try:
        from app import app
        
        routes = [rule.rule for rule in app.url_map.iter_rules()]
        
        assert '/' in routes, "Main route missing"
        assert '/upload' in routes, "Upload route missing"
        assert '/health' in routes, "Health check route missing"
        
        print("✓ All required routes defined:")
        for route in ['/', '/upload', '/health']:
            print(f"  - {route}")
        
        return True
    except Exception as e:
        print(f"✗ Route error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("Research Portal - Setup Verification")
    print("=" * 50)
    
    tests = [
        test_imports,
        test_app_structure,
        test_directories,
        test_routes,
        test_env_config,
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 50)
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✓ All tests passed ({passed}/{total})")
        print("\n🚀 Ready to deploy!")
        print("\nNext steps:")
        print("1. Ensure OPENAI_API_KEY is set in .env")
        print("2. Run: python app.py")
        print("3. Open: http://localhost:5000")
        print("4. Test with: sample_transcript.txt")
    else:
        print(f"⚠ Some tests failed ({passed}/{total})")
        print("\nPlease fix the issues above before deploying")
        sys.exit(1)
    
    print("=" * 50)

if __name__ == '__main__':
    main()
