"""
Flask API Server
Provides REST API endpoints for the compliance gap finder
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import json
from datetime import datetime
from file_converter import FileConverter
from rag_processor import RAGProcessor
from gap_finder import GapFinder
from pdf_export import PDFExporter

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend

# Configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
OUTPUT_FOLDER = os.path.join(os.path.dirname(__file__), '..', 'output')
REGULATIONS_PATH = os.path.join(os.path.dirname(__file__), '..', 'Regulation ', 'regulations.json')
ALLOWED_EXTENSIONS = {'pdf', 'docx'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

# Create necessary directories
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Initialize components
converter = FileConverter()
rag_processor = None
gap_finder = GapFinder()
pdf_exporter = PDFExporter()


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'regulations_loaded': rag_processor is not None
    })


@app.route('/api/analyze', methods=['POST'])
def analyze_moe():
    """
    Analyze MOE document
    
    Expects:
        - multipart/form-data with 'moe_file' field containing PDF or DOCX
    
    Returns:
        - JSON with analysis results
    """
    global rag_processor
    
    # Check if file is present
    if 'moe_file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['moe_file']
    
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Only PDF and DOCX are allowed'}), 400
    
    try:
        # Save uploaded file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        unique_filename = f"{timestamp}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(file_path)
        
        # Initialize RAG processor if not already done
        if rag_processor is None:
            # Use configured model (defaults to fast MiniLM model)
            from config import EMBEDDING_MODEL
            rag_processor = RAGProcessor(REGULATIONS_PATH, model_name=EMBEDDING_MODEL)
        
        # Step 1: Convert file
        converted_moe = converter.convert_file(file_path)
        moe_text = converted_moe['full_text']
        
        # Step 2: Process with RAG
        analysis_results = rag_processor.process_moe(moe_text)
        
        # Step 3: Generate gap report
        gap_report = gap_finder.generate_gap_report(analysis_results)
        
        # Step 4: Save results
        results_filename = f"analysis_{timestamp}.json"
        results_path = os.path.join(OUTPUT_FOLDER, results_filename)
        
        simplified_results = {
            'metadata': {
                'moe_file': filename,
                'analysis_date': datetime.now().isoformat(),
                'total_regulations': len(analysis_results)
            },
            'summary': gap_report['summary'],
            'findings': analysis_results
        }
        
        with open(results_path, 'w', encoding='utf-8') as f:
            json.dump(simplified_results, f, indent=2, ensure_ascii=False)
        
        # Clean up uploaded file (optional)
        # os.remove(file_path)
        
        return jsonify({
            'success': True,
            'results': simplified_results,
            'results_file': results_filename
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/results/<filename>', methods=['GET'])
def get_results(filename):
    """Get analysis results by filename"""
    try:
        results_path = os.path.join(OUTPUT_FOLDER, filename)
        
        if not os.path.exists(results_path):
            return jsonify({'error': 'Results not found'}), 404
        
        with open(results_path, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        return jsonify(results)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/export/pdf', methods=['POST'])
def export_pdf():
    """
    Export analysis results to PDF
    
    Expects:
        - JSON body with 'results_file' field
    
    Returns:
        - PDF file download
    """
    try:
        data = request.get_json()
        results_filename = data.get('results_file')
        
        if not results_filename:
            return jsonify({'error': 'No results file specified'}), 400
        
        results_path = os.path.join(OUTPUT_FOLDER, results_filename)
        
        if not os.path.exists(results_path):
            return jsonify({'error': 'Results not found'}), 404
        
        # Generate PDF
        pdf_filename = results_filename.replace('.json', '.pdf')
        pdf_path = os.path.join(OUTPUT_FOLDER, pdf_filename)
        
        # Load results to get MOE filename
        with open(results_path, 'r', encoding='utf-8') as f:
            results = json.load(f)
        
        moe_filename = results.get('metadata', {}).get('moe_file', 'Unknown')
        
        pdf_exporter.generate_report(results_path, pdf_path, moe_filename)
        
        return send_file(
            pdf_path,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=pdf_filename
        )
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/regulations', methods=['GET'])
def get_regulations():
    """Get list of all regulations"""
    try:
        with open(REGULATIONS_PATH, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        regulations = data.get('regulations', [])
        
        return jsonify({
            'total': len(regulations),
            'regulations': [
                {
                    'code': reg.get('code'),
                    'title': reg.get('title'),
                    'page': reg.get('page')
                }
                for reg in regulations[:100]  # Limit to first 100 for performance
            ]
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get overall statistics from all analyses"""
    try:
        # Get all result files
        result_files = [f for f in os.listdir(OUTPUT_FOLDER) if f.startswith('analysis_') and f.endswith('.json')]
        
        if not result_files:
            return jsonify({
                'total_analyses': 0,
                'message': 'No analyses found'
            })
        
        # Load latest analysis
        latest_file = sorted(result_files)[-1]
        latest_path = os.path.join(OUTPUT_FOLDER, latest_file)
        
        with open(latest_path, 'r', encoding='utf-8') as f:
            latest_results = json.load(f)
        
        return jsonify({
            'total_analyses': len(result_files),
            'latest_analysis': {
                'filename': latest_file,
                'date': latest_results.get('metadata', {}).get('analysis_date'),
                'summary': latest_results.get('summary')
            }
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    print("="*60)
    print("EASA Part-145 Compliance Gap Finder API Server")
    print("="*60)
    print(f"Regulations path: {REGULATIONS_PATH}")
    print(f"Upload folder: {UPLOAD_FOLDER}")
    print(f"Output folder: {OUTPUT_FOLDER}")
    print("="*60)
    
    # Note: RAG processor will be initialized on first request
    # This avoids long startup time for BERT embedding computation
    print("⚡ Fast startup mode: BERT will load on first analysis request")
    print("   (This avoids computing 150+ embeddings at startup)")
    
    print("="*60)
    print("✅ Server ready on http://localhost:5002")
    print("="*60)
    print("\n🌐 Open your browser and navigate to:")
    print("   file:///Users/mac/Desktop/junction%202025/frontend/upload.html")
    print("\n   Or start a web server:")
    print("   cd frontend && python3 -m http.server 8000")
    print("   Then open: http://localhost:8000/upload.html")
    print("="*60 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5002)