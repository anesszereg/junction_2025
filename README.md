# EASA Part-145 Compliance Gap Finder

An AI-powered web application that analyzes Maintenance Organization Exposition (MOE) documents against EASA Part-145 regulations to identify compliance gaps, partial compliance, and non-compliance issues.

![EASA Part-145 Compliance](https://img.shields.io/badge/EASA-Part--145-blue)
![Python](https://img.shields.io/badge/Python-3.8+-green)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 🚀 Features

### Core Functionality
- **📄 MOE Document Upload**: Support for PDF and DOCX formats (max 50MB)
- **🧠 AI-Powered Analysis**: RAG (Retrieval-Augmented Generation) based semantic comparison using sentence transformers
- **🔍 Advanced Search**: Real-time search with text highlighting across all findings
- **📊 Smart Filtering**: Filter by compliance status (Missing, Non-Compliant, Partial, Compliant)
- **🎯 Multi-Field Search**: Search across regulation IDs, requirement text, gap analysis, and recommendations
- **💡 Smart Recommendations**: Actionable suggestions for each compliance finding
- **📑 PDF Export**: Professional compliance reports with highlighted findings
- **🎨 Modern UI**: Clean, professional interface with gradient accents

### Analysis Features
- **Section-Based Organization**: Results grouped by MOE sections for easy navigation
- **Risk Level Assessment**: High, Medium, and Low risk categorization
- **Similarity Scoring**: Cosine similarity scores showing match confidence
- **Status Badges**: Visual indicators for compliance status
- **Expandable Details**: Collapsible sections for better readability

## 🏗️ Architecture

### Backend (Python)
- **file_converter.py**: Converts PDF/DOCX to text
- **rag_processor.py**: Semantic analysis using sentence transformers
- **gap_finder.py**: Identifies and categorizes compliance gaps
- **analyze.py**: Main orchestrator for analysis workflow
- **pdf_export.py**: Generates professional PDF reports
- **app.py**: Flask REST API server

### Frontend (HTML/CSS/JS)
- **upload.html**: MOE document upload interface with drag-and-drop
- **load_demo.html**: Demo data loader for pre-analyzed MOE
- **analysis.html**: Detailed gap analysis results with search and filters
- **results_enhanced.js**: Main results rendering and interaction logic
- **pdf_export_enhanced.js**: Client-side PDF export functionality
- **upload.js**: File upload and validation logic

### Data Structure
- **regulations.json**: Preloaded EASA Part-145 regulations database
- **moe_analysis_result.json**: Demo analysis results for testing
- **sections/**: Individual MOE section analysis files

## 📋 Requirements

- Python 3.8 or higher
- Modern web browser (Chrome, Firefox, Safari, Edge)
- 4GB RAM minimum (8GB recommended for large documents)

## 🔧 Installation

### 1. Clone or Download the Project

```bash
cd "junction 2025"
```

### 2. Install Python Dependencies

```bash
pip install -r requirements.txt
```

**Note**: First installation may take several minutes as it downloads ML models (~500MB).

### 3. Verify Regulations File

Ensure the regulations file exists:
```bash
ls "Regulation /regulations.json"
```

## 🚀 Usage

### Quick Start with Demo Data

The easiest way to see the application in action:

1. **Open the upload page**:
   ```bash
   cd frontend
   open upload.html  # macOS
   # or just double-click upload.html
   ```

2. **Upload any file** (the system will simulate processing)

3. **View demo results**: The app automatically loads pre-analyzed MOE data

### Option 1: Web Application (Full Stack)

#### Start the Backend API Server

```bash
cd backend
python app.py
```

The API server will start on `http://localhost:5002`

#### Open the Frontend

Open `frontend/upload.html` in your web browser, or serve it using a simple HTTP server:

```bash
cd frontend
python -m http.server 8000
```

Then navigate to `http://localhost:8000/upload.html`

### Option 2: Command-Line Analysis

Analyze an MOE document directly from the command line:

```bash
cd backend
python analyze.py "../Regulation /regulations.json" "path/to/moe_document.pdf" "../output"
```

**Output files** will be created in the `output/` directory:
- `gap_results.json`: Complete gap analysis report
- `analysis_results.json`: Simplified results for frontend
- `moe_converted.json`: Converted MOE text

### Option 3: Generate PDF Report

Generate a PDF report from existing analysis results:

```bash
cd backend
python pdf_export.py "../output/analysis_results.json" "../output/compliance_report.pdf" "MOE_Document.pdf"
```

## 📊 Understanding the Results

### Compliance Status

- **✅ Compliant** (70-100%): MOE adequately addresses the regulation
- **⚠️ Partially Compliant** (40-69%): Some elements covered, but gaps exist
- **❌ Non-Compliant** (1-39%): Minimal coverage of requirements
- **❓ Missing** (0%): No matching procedure found in MOE

### Risk Levels

- **🔴 High Risk**: Critical compliance gaps requiring immediate attention
- **🟡 Medium Risk**: Significant gaps that should be addressed
- **🟢 Low Risk**: Minor improvements or clarifications needed

### Search & Filter Features

#### Search Functionality
The search bar searches across:
- **Regulation IDs**: e.g., "145.A.30", "145.A.40"
- **Regulation Text**: Full requirement descriptions
- **Gap Analysis**: Compliance gap descriptions
- **Recommendations**: Suggested corrective actions

Search results are **highlighted in yellow** for easy identification.

#### Filter Options
- **Status Filter**: Filter by compliance status (All, Missing, Non-Compliant, Partial, Compliant)
- **Quick Filter Chips**: One-click filtering with result counts
- **Sort Options**: 
  - Score (Low to High / High to Low)
  - By Severity
  - By Regulation ID

### Result Files

**gap_results.json** structure:
```json
{
  "summary": {
    "total_regulations": 50,
    "average_score": 67.5,
    "total_findings": 28,
    "missing_count": 5,
    "non_compliant_count": 8,
    "partial_count": 15,
    "compliant_count": 22
  },
  "findings": [
    {
      "regulation_id": "145.A.30",
      "regulation_title": "Personnel Requirements",
      "score": 52,
      "status": "partial",
      "severity": "major",
      "explanation": "...",
      "recommendation": "..."
    }
  ]
}
```

## 🎯 API Endpoints

### POST /api/analyze
Upload and analyze MOE document
- **Input**: multipart/form-data with `moe_file`
- **Output**: JSON with analysis results

### GET /api/results/<filename>
Retrieve analysis results by filename

### POST /api/export/pdf
Export results to PDF
- **Input**: JSON with `results_file`
- **Output**: PDF file download

### GET /api/health
Health check endpoint

### GET /api/regulations
Get list of all regulations

### GET /api/statistics
Get overall statistics from all analyses

## 🔬 How It Works

### 1. Document Conversion
MOE documents (PDF/DOCX) are converted to plain text using PyPDF2 and python-docx libraries.

### 2. Text Embedding
Both regulations and MOE sections are converted to semantic embeddings using the `sentence-transformers` library with the `all-MiniLM-L6-v2` model.

### 3. Semantic Comparison
Cosine similarity is calculated between each regulation and all MOE sections to find the best matches.

### 4. Scoring & Classification
- Similarity scores (0-1) are converted to percentages (0-100%)
- Status is determined based on score thresholds
- Severity is assigned based on status and score

### 5. Gap Analysis
For each finding, the system generates:
- **Explanation**: Why the score is what it is
- **Recommendation**: How to improve compliance
- **Matched Section**: Best matching MOE text (if any)

## 📁 Project Structure

```
junction 2025/
├── backend/
│   ├── analyze.py              # Main analysis orchestrator
│   ├── app.py                  # Flask API server (port 5002)
│   ├── file_converter.py       # Document conversion (PDF/DOCX)
│   ├── gap_finder.py           # Gap identification logic
│   ├── pdf_export.py           # PDF report generation
│   ├── rag_processor.py        # RAG-based semantic analysis
│   ├── sections/               # Individual section analysis files
│   │   ├── MOE-0001.json
│   │   ├── MOE-0002.json
│   │   └── ...
│   └── uploads/                # Uploaded MOE files storage
├── frontend/
│   ├── analysis.html           # Main gap analysis results page
│   ├── load_demo.html          # Demo data loader page
│   ├── upload.html             # File upload interface
│   ├── results_enhanced.js     # Results rendering & interaction
│   ├── pdf_export_enhanced.js  # Client-side PDF export
│   ├── upload.js               # Upload logic & validation
│   └── moe_analysis_result.json # Demo analysis data
├── output/
│   ├── analysis_results.json   # Processed analysis results
│   ├── gap_results.json        # Detailed gap analysis
│   ├── moe_analysis_result.json # Demo MOE analysis
│   └── compliance_report.pdf   # Generated PDF reports
├── Regulation /
│   └── regulations.json        # EASA Part-145 regulations database
├── requirements.txt            # Python dependencies
├── UPLOAD_FLOW_GUIDE.md       # Upload flow documentation
└── README.md                  # This file
```

## 🛠️ Customization

### Adjust Score Thresholds

Edit `backend/rag_processor.py`, method `score_compliance()`:

```python
def score_compliance(self, similarity: float) -> Tuple[int, str]:
    percentage = similarity * 100
    
    if percentage >= 70:  # Change threshold here
        status = "compliant"
    elif percentage >= 40:  # Change threshold here
        status = "partial"
    # ...
```

### Add More Regulations

Add regulations to `Regulation /regulations.json`:

```json
{
  "code": "145.A.XX",
  "page": 123,
  "title": "New Regulation Title",
  "context": "Full text of the regulation..."
}
```

### Customize PDF Report

Edit `backend/pdf_export.py` to modify:
- Report layout and styling
- Section content
- Color schemes
- Fonts and sizes

## 🐛 Troubleshooting

### Issue: "Module not found" errors
**Solution**: Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Issue: Analysis is very slow
**Solution**: 
- First run downloads ML models (~500MB) - this is normal
- Subsequent runs will be faster
- Large MOE documents (>100 pages) may take 3-5 minutes

### Issue: "Regulations file not found"
**Solution**: Verify the path to regulations.json:
```bash
ls "Regulation /regulations.json"
```

### Issue: CORS errors in browser
**Solution**: 
- Use the Flask API server (app.py) instead of opening HTML files directly
- Or serve frontend files using a local HTTP server

## 📝 License

MIT License - feel free to use and modify for your needs.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## 📧 Support

For questions or issues, please create an issue in the project repository.

## 🎓 Credits

Built using:
- **Flask**: Web framework for REST API
- **Sentence Transformers**: Semantic embeddings (all-MiniLM-L6-v2 model)
- **jsPDF & html2canvas**: Client-side PDF generation
- **TailwindCSS**: Modern UI styling framework
- **Font Awesome**: Icon library
- **PyPDF2 & python-docx**: Document parsing libraries

## 🔄 Workflow

1. **Upload**: User uploads MOE document (PDF/DOCX)
2. **Convert**: Document is converted to plain text
3. **Embed**: Text is converted to semantic embeddings
4. **Compare**: Embeddings are compared with regulation embeddings
5. **Score**: Similarity scores determine compliance status
6. **Analyze**: Gap analysis and recommendations are generated
7. **Display**: Results are shown with search, filter, and export options

## 🎯 Key Features Explained

### Text Highlighting
- Search terms are automatically highlighted in yellow
- Works across all searchable fields
- Case-insensitive matching

### PDF Export
- Export selected findings or all results
- Includes regulation details, gap analysis, and recommendations
- Professional formatting with color-coded status indicators

### Demo Mode
- Pre-loaded analysis results for quick demonstration
- No backend required for demo
- Simulated upload process with progress indicator

---

**⚠️ Important Note**: This tool is designed to assist with compliance analysis but should not replace professional regulatory review. Always consult with qualified aviation compliance experts for final certification decisions.

**✈️ Built for EASA Part-145 Maintenance Organizations**
