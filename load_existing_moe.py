"""
Load existing MOE analysis from sections folder and format for frontend
"""

import json
import os
from datetime import datetime

def load_moe_sections(sections_dir='sections'):
    """Load all MOE sections from JSON files"""
    sections = []
    
    for filename in sorted(os.listdir(sections_dir)):
        if filename.endswith('.json'):
            filepath = os.path.join(sections_dir, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                section_data = json.load(f)
                sections.append(section_data)
    
    return sections

def convert_to_frontend_format(sections):
    """Convert MOE sections to frontend-compatible format"""
    
    # Calculate overall statistics
    total_findings = sum(len(s['findings']) for s in sections)
    
    compliance_counts = {
        'compliant': 0,
        'partially_compliant': 0,
        'non_compliant': 0
    }
    
    risk_counts = {
        'high': 0,
        'medium': 0,
        'low': 0
    }
    
    for section in sections:
        compliance_counts[section['overall_compliance']] += 1
        for finding in section['findings']:
            risk_counts[finding['risk']] += 1
    
    # Calculate compliance percentage
    total_sections = len(sections)
    compliant_pct = (compliance_counts['compliant'] / total_sections * 100) if total_sections > 0 else 0
    partial_pct = (compliance_counts['partially_compliant'] / total_sections * 100) if total_sections > 0 else 0
    non_compliant_pct = (compliance_counts['non_compliant'] / total_sections * 100) if total_sections > 0 else 0
    
    overall_compliance_score = compliant_pct + (partial_pct * 0.5)
    
    # Format for frontend
    result = {
        'moe_filename': 'AI anonyymi MOE.docx',
        'analysis_date': datetime.now().isoformat(),
        'summary': {
            'total_sections': total_sections,
            'total_findings': total_findings,
            'compliance_score': round(overall_compliance_score, 1),
            'compliant_sections': compliance_counts['compliant'],
            'partially_compliant_sections': compliance_counts['partially_compliant'],
            'non_compliant_sections': compliance_counts['non_compliant'],
            'high_risk_findings': risk_counts['high'],
            'medium_risk_findings': risk_counts['medium'],
            'low_risk_findings': risk_counts['low']
        },
        'sections': []
    }
    
    # Convert each section
    for section in sections:
        section_result = {
            'section_id': section['moe_section_id'],
            'section_title': section['moe_section_title'],
            'summary': section['summary'],
            'overall_compliance': section['overall_compliance'],
            'findings': []
        }
        
        # Convert findings
        for finding in section['findings']:
            finding_result = {
                'regulation_id': finding['requirement_id'],
                'regulation_text': finding['requirement_excerpt'],
                'similarity_score': 85.0 if finding['compliance'] == 'compliant' else 60.0 if finding['compliance'] == 'partially_compliant' else 30.0,
                'compliance_status': finding['compliance'],
                'gap_description': finding['reasoning'],
                'risk_level': finding['risk'],
                'recommendation': finding['recommended_fix'],
                'moe_excerpt': section['summary'][:200] + '...'
            }
            section_result['findings'].append(finding_result)
        
        result['sections'].append(section_result)
    
    return result

def main():
    """Load MOE data and save in frontend format"""
    print("Loading MOE sections from /backend/sections/...")
    sections = load_moe_sections()
    print(f"✓ Loaded {len(sections)} sections")
    
    print("Converting to frontend format...")
    result = convert_to_frontend_format(sections)
    print(f"✓ Converted {result['summary']['total_findings']} findings")
    
    # Save to output file
    output_path = '../output/moe_analysis_result.json'
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    
    print(f"✓ Saved to {output_path}")
    
    # Print summary
    print("\n" + "="*60)
    print("📊 ANALYSIS SUMMARY")
    print("="*60)
    print(f"MOE Document: {result['moe_filename']}")
    print(f"Total Sections: {result['summary']['total_sections']}")
    print(f"Total Findings: {result['summary']['total_findings']}")
    print(f"Compliance Score: {result['summary']['compliance_score']}%")
    print(f"\nCompliance Breakdown:")
    print(f"  Compliant: {result['summary']['compliant_sections']}")
    print(f"  Partially Compliant: {result['summary']['partially_compliant_sections']}")
    print(f"  Non-Compliant: {result['summary']['non_compliant_sections']}")
    print(f"\nRisk Distribution:")
    print(f"  High Risk: {result['summary']['high_risk_findings']}")
    print(f"  Medium Risk: {result['summary']['medium_risk_findings']}")
    print(f"  Low Risk: {result['summary']['low_risk_findings']}")
    print("="*60)
    
    return result

if __name__ == '__main__':
    main()
