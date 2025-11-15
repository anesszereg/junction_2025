"""
System Test Script
Tests all components of the compliance gap finder
"""

import os
import sys

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    modules = [
        ('flask', 'Flask'),
        ('flask_cors', 'Flask-CORS'),
        ('PyPDF2', 'PyPDF2'),
        ('docx', 'python-docx'),
        ('sentence_transformers', 'Sentence Transformers'),
        ('sklearn', 'scikit-learn'),
        ('numpy', 'NumPy'),
        ('reportlab', 'ReportLab')
    ]
    
    failed = []
    
    for module, name in modules:
        try:
            __import__(module)
            print(f"  ✓ {name}")
        except ImportError:
            print(f"  ✗ {name} - NOT INSTALLED")
            failed.append(name)
    
    if failed:
        print(f"\n❌ Missing modules: {', '.join(failed)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("\n✓ All modules installed successfully\n")
    return True


def test_files():
    """Test if all required files exist"""
    print("Testing file structure...")
    
    base_dir = os.path.dirname(os.path.dirname(__file__))
    
    files = [
        'backend/file_converter.py',
        'backend/rag_processor.py',
        'backend/gap_finder.py',
        'backend/analyze.py',
        'backend/pdf_export.py',
        'backend/app.py',
        'frontend/upload.html',
        'frontend/analysis.html',
        'frontend/dashboard.html',
        'frontend/results.css',
        'frontend/results.js',
        'frontend/dashboard.js',
        'Regulation /regulations.json',
        'requirements.txt',
        'README.md'
    ]
    
    missing = []
    
    for file in files:
        file_path = os.path.join(base_dir, file)
        if os.path.exists(file_path):
            print(f"  ✓ {file}")
        else:
            print(f"  ✗ {file} - NOT FOUND")
            missing.append(file)
    
    if missing:
        print(f"\n❌ Missing files: {', '.join(missing)}")
        return False
    
    print("\n✓ All files present\n")
    return True


def test_regulations():
    """Test if regulations file is valid"""
    print("Testing regulations file...")
    
    base_dir = os.path.dirname(os.path.dirname(__file__))
    reg_path = os.path.join(base_dir, 'Regulation ', 'regulations.json')
    
    try:
        import json
        with open(reg_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        if 'regulations' not in data:
            print("  ✗ Invalid format: 'regulations' key not found")
            return False
        
        reg_count = len(data['regulations'])
        print(f"  ✓ Loaded {reg_count} regulations")
        
        # Check first regulation structure
        if reg_count > 0:
            first_reg = data['regulations'][0]
            required_keys = ['code', 'title', 'context']
            for key in required_keys:
                if key not in first_reg:
                    print(f"  ✗ Missing key '{key}' in regulation")
                    return False
            print(f"  ✓ Valid regulation structure")
        
        print("\n✓ Regulations file is valid\n")
        return True
        
    except Exception as e:
        print(f"  ✗ Error loading regulations: {str(e)}")
        return False


def test_components():
    """Test if components can be initialized"""
    print("Testing components...")
    
    try:
        from file_converter import FileConverter
        converter = FileConverter()
        print("  ✓ FileConverter initialized")
    except Exception as e:
        print(f"  ✗ FileConverter failed: {str(e)}")
        return False
    
    try:
        from gap_finder import GapFinder
        gap_finder = GapFinder()
        print("  ✓ GapFinder initialized")
    except Exception as e:
        print(f"  ✗ GapFinder failed: {str(e)}")
        return False
    
    try:
        from pdf_export import PDFExporter
        pdf_exporter = PDFExporter()
        print("  ✓ PDFExporter initialized")
    except Exception as e:
        print(f"  ✗ PDFExporter failed: {str(e)}")
        return False
    
    print("\n✓ All components working\n")
    return True


def test_rag_processor():
    """Test RAG processor initialization (may take time)"""
    print("Testing RAG Processor (this may take a minute)...")
    
    base_dir = os.path.dirname(os.path.dirname(__file__))
    reg_path = os.path.join(base_dir, 'Regulation ', 'regulations.json')
    
    try:
        from rag_processor import RAGProcessor
        print("  ⏳ Loading sentence transformer model...")
        rag = RAGProcessor(reg_path)
        print(f"  ✓ RAG Processor initialized with {len(rag.regulation_embeddings)} regulations")
        print("\n✓ RAG Processor working\n")
        return True
    except Exception as e:
        print(f"  ✗ RAG Processor failed: {str(e)}")
        return False


def main():
    """Run all tests"""
    print("="*60)
    print("EASA Part-145 Compliance Gap Finder - System Test")
    print("="*60)
    print()
    
    tests = [
        ("Imports", test_imports),
        ("File Structure", test_files),
        ("Regulations", test_regulations),
        ("Components", test_components),
        ("RAG Processor", test_rag_processor)
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ {name} test crashed: {str(e)}\n")
            results.append((name, False))
    
    # Summary
    print("="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status:10} {name}")
    
    print("="*60)
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n✅ All tests passed! System is ready to use.")
        print("\nNext steps:")
        print("  1. Start the server: python app.py")
        print("  2. Open frontend/upload.html in your browser")
        print("  3. Upload an MOE document to analyze")
        return 0
    else:
        print("\n❌ Some tests failed. Please fix the issues above.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
