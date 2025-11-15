"""
Main Analysis Orchestrator
Coordinates the full compliance gap analysis workflow
"""

import os
import sys
import json
from datetime import datetime
from file_converter import FileConverter
from rag_processor import RAGProcessor
from gap_finder import GapFinder


class ComplianceAnalyzer:
    """Main orchestrator for compliance gap analysis"""
    
    def __init__(self, regulations_path: str):
        """
        Initialize the analyzer
        
        Args:
            regulations_path: Path to regulations.json file
        """
        self.regulations_path = regulations_path
        self.converter = FileConverter()
        self.rag_processor = None
        self.gap_finder = GapFinder()
        
        print("Initializing Compliance Analyzer...")
        print(f"Loading regulations from: {regulations_path}")
        
        # Initialize RAG processor with regulations using BERT
        try:
            self.rag_processor = RAGProcessor(regulations_path, model_name='bert-base-nli-mean-tokens')
            print("✓ RAG Processor initialized successfully with BERT")
        except Exception as e:
            print(f"✗ Error initializing RAG Processor: {str(e)}")
            raise
    
    def analyze_moe(self, moe_file_path: str, output_dir: str = None) -> Dict:
        """
        Perform complete analysis of MOE document
        
        Args:
            moe_file_path: Path to MOE file (PDF or DOCX)
            output_dir: Directory to save output files (default: ./output)
            
        Returns:
            Complete analysis results dictionary
        """
        if output_dir is None:
            output_dir = os.path.join(os.path.dirname(__file__), '..', 'output')
        
        # Create output directory if it doesn't exist
        os.makedirs(output_dir, exist_ok=True)
        
        print("\n" + "="*60)
        print("EASA Part-145 Compliance Gap Analysis")
        print("="*60)
        print(f"MOE File: {os.path.basename(moe_file_path)}")
        print(f"Analysis started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60 + "\n")
        
        # Step 1: Convert MOE file to text
        print("Step 1: Converting MOE file to text...")
        try:
            converted_moe = self.converter.convert_file(moe_file_path)
            moe_text = converted_moe['full_text']
            print(f"✓ Converted {converted_moe['metadata']['format'].upper()} file")
            print(f"  - Pages/Paragraphs: {converted_moe['metadata'].get('pages', converted_moe['metadata'].get('paragraphs', 0))}")
            print(f"  - Text length: {len(moe_text)} characters\n")
            
            # Save converted MOE
            moe_json_path = os.path.join(output_dir, 'moe_converted.json')
            self.converter.save_to_json(converted_moe, moe_json_path)
            print(f"✓ Saved converted MOE to: {moe_json_path}\n")
            
        except Exception as e:
            print(f"✗ Error converting MOE file: {str(e)}")
            raise
        
        # Step 2: Process MOE with RAG
        print("Step 2: Performing RAG-based semantic analysis...")
        try:
            analysis_results = self.rag_processor.process_moe(moe_text)
            print(f"✓ Analyzed {len(analysis_results)} regulations\n")
        except Exception as e:
            print(f"✗ Error during RAG analysis: {str(e)}")
            raise
        
        # Step 3: Generate gap report
        print("Step 3: Generating gap analysis report...")
        try:
            gap_report = self.gap_finder.generate_gap_report(analysis_results)
            print("✓ Gap report generated")
            print(f"  - Total findings: {gap_report['summary']['total_findings']}")
            print(f"  - Average compliance score: {gap_report['summary']['average_score']}%")
            print(f"  - Compliance rate: {gap_report['summary']['compliance_rate']}%\n")
        except Exception as e:
            print(f"✗ Error generating gap report: {str(e)}")
            raise
        
        # Step 4: Save results
        print("Step 4: Saving analysis results...")
        try:
            # Save main gap results
            gap_results_path = os.path.join(output_dir, 'gap_results.json')
            self.gap_finder.save_report(gap_report, gap_results_path)
            print(f"✓ Saved gap results to: {gap_results_path}")
            
            # Save simplified results for frontend
            simplified_results = {
                'metadata': {
                    'moe_file': os.path.basename(moe_file_path),
                    'analysis_date': datetime.now().isoformat(),
                    'total_regulations': len(analysis_results)
                },
                'summary': gap_report['summary'],
                'findings': analysis_results
            }
            
            simplified_path = os.path.join(output_dir, 'analysis_results.json')
            with open(simplified_path, 'w', encoding='utf-8') as f:
                json.dump(simplified_results, f, indent=2, ensure_ascii=False)
            print(f"✓ Saved simplified results to: {simplified_path}\n")
            
        except Exception as e:
            print(f"✗ Error saving results: {str(e)}")
            raise
        
        # Print summary
        print("="*60)
        print("ANALYSIS SUMMARY")
        print("="*60)
        summary = gap_report['summary']
        print(f"Total Regulations Analyzed: {summary['total_regulations']}")
        print(f"Average Compliance Score: {summary['average_score']}%")
        print(f"Compliance Rate: {summary['compliance_rate']}%")
        print(f"\nFindings Breakdown:")
        print(f"  🔴 Missing Procedures: {summary['missing_count']}")
        print(f"  🟠 Non-Compliant: {summary['non_compliant_count']}")
        print(f"  🟡 Partial Compliance: {summary['partial_count']}")
        print(f"  🟢 Compliant: {summary['compliant_count']}")
        print(f"\nSeverity Breakdown:")
        print(f"  ⚠️  Critical: {summary['critical_count']}")
        print(f"  ⚡ Major: {summary['major_count']}")
        print(f"  ℹ️  Minor: {summary['minor_count']}")
        print("="*60)
        print(f"Analysis completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*60 + "\n")
        
        return {
            'success': True,
            'gap_report': gap_report,
            'output_files': {
                'gap_results': gap_results_path,
                'simplified_results': simplified_path,
                'converted_moe': moe_json_path
            }
        }


def main():
    """Main entry point for command-line usage"""
    if len(sys.argv) < 3:
        print("Usage: python analyze.py <regulations_path> <moe_file_path> [output_dir]")
        print("\nExample:")
        print("  python analyze.py ../Regulation/regulations.json ./moe_document.pdf ./output")
        sys.exit(1)
    
    regulations_path = sys.argv[1]
    moe_file_path = sys.argv[2]
    output_dir = sys.argv[3] if len(sys.argv) > 3 else None
    
    # Validate inputs
    if not os.path.exists(regulations_path):
        print(f"Error: Regulations file not found: {regulations_path}")
        sys.exit(1)
    
    if not os.path.exists(moe_file_path):
        print(f"Error: MOE file not found: {moe_file_path}")
        sys.exit(1)
    
    # Run analysis
    try:
        analyzer = ComplianceAnalyzer(regulations_path)
        result = analyzer.analyze_moe(moe_file_path, output_dir)
        
        if result['success']:
            print("\n✓ Analysis completed successfully!")
            print(f"\nOutput files:")
            for name, path in result['output_files'].items():
                print(f"  - {name}: {path}")
        else:
            print("\n✗ Analysis failed")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n✗ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
