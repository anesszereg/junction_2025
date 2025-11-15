"""
File Converter Module
Converts PDF and DOCX files to text for analysis
"""

import os
import json
from typing import Dict, List
import PyPDF2
from docx import Document


class FileConverter:
    """Handles conversion of PDF and DOCX files to text"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.docx']
    
    def convert_file(self, file_path: str) -> Dict[str, any]:
        """
        Convert a file to text based on its extension
        
        Args:
            file_path: Path to the file to convert
            
        Returns:
            Dictionary containing extracted text and metadata
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_ext}")
        
        if file_ext == '.pdf':
            return self._convert_pdf(file_path)
        elif file_ext == '.docx':
            return self._convert_docx(file_path)
    
    def _convert_pdf(self, file_path: str) -> Dict[str, any]:
        """Convert PDF to text"""
        text_content = []
        metadata = {
            'filename': os.path.basename(file_path),
            'format': 'pdf',
            'pages': 0
        }
        
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                metadata['pages'] = len(pdf_reader.pages)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    text = page.extract_text()
                    if text.strip():
                        text_content.append({
                            'page': page_num + 1,
                            'text': text.strip()
                        })
        
        except Exception as e:
            raise Exception(f"Error converting PDF: {str(e)}")
        
        return {
            'metadata': metadata,
            'content': text_content,
            'full_text': '\n\n'.join([item['text'] for item in text_content])
        }
    
    def _convert_docx(self, file_path: str) -> Dict[str, any]:
        """Convert DOCX to text"""
        text_content = []
        metadata = {
            'filename': os.path.basename(file_path),
            'format': 'docx',
            'paragraphs': 0
        }
        
        try:
            doc = Document(file_path)
            metadata['paragraphs'] = len(doc.paragraphs)
            
            for para_num, paragraph in enumerate(doc.paragraphs):
                text = paragraph.text.strip()
                if text:
                    text_content.append({
                        'paragraph': para_num + 1,
                        'text': text
                    })
        
        except Exception as e:
            raise Exception(f"Error converting DOCX: {str(e)}")
        
        return {
            'metadata': metadata,
            'content': text_content,
            'full_text': '\n\n'.join([item['text'] for item in text_content])
        }
    
    def save_to_json(self, converted_data: Dict, output_path: str):
        """Save converted data to JSON file"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(converted_data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            raise Exception(f"Error saving to JSON: {str(e)}")


if __name__ == "__main__":
    # Test the converter
    converter = FileConverter()
    print("File Converter Module Ready")
    print(f"Supported formats: {converter.supported_formats}")
