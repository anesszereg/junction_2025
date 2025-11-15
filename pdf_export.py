"""
PDF Export Module
Generates professional PDF reports from gap analysis results
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.platypus.flowables import HRFlowable
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
import json
import os


class PDFExporter:
    """Generates PDF reports from analysis results"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f2937'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#4b5563'),
            spaceAfter=20,
            fontName='Helvetica-Bold'
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#667eea'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Body text
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.HexColor('#374151'),
            spaceAfter=6,
            leading=14
        ))
    
    def generate_report(self, results_path: str, output_path: str, moe_filename: str = None):
        """
        Generate PDF report from analysis results
        
        Args:
            results_path: Path to gap_results.json or analysis_results.json
            output_path: Path where PDF should be saved
            moe_filename: Name of the MOE file analyzed
        """
        # Load results
        with open(results_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Extract data
        if 'summary' in data and 'findings' in data:
            # Simplified format
            summary = data['summary']
            findings = data['findings']
            metadata = data.get('metadata', {})
        elif 'summary' in data and 'all_findings' in data:
            # Full gap report format
            summary = data['summary']
            findings = data['all_findings']
            metadata = {}
        else:
            raise ValueError("Invalid results format")
        
        # Create PDF
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        # Build content
        story = []
        
        # Title page
        story.extend(self._create_title_page(moe_filename or metadata.get('moe_file', 'Unknown'), metadata))
        story.append(PageBreak())
        
        # Executive summary
        story.extend(self._create_executive_summary(summary))
        story.append(Spacer(1, 0.3*inch))
        
        # Summary statistics
        story.extend(self._create_summary_statistics(summary))
        story.append(PageBreak())
        
        # Detailed findings
        story.extend(self._create_detailed_findings(findings))
        
        # Build PDF
        doc.build(story)
        
        return output_path
    
    def _create_title_page(self, moe_filename, metadata):
        """Create title page"""
        elements = []
        
        # Add spacing
        elements.append(Spacer(1, 1.5*inch))
        
        # Title
        title = Paragraph("EASA Part-145<br/>Compliance Gap Analysis Report", self.styles['CustomTitle'])
        elements.append(title)
        elements.append(Spacer(1, 0.5*inch))
        
        # MOE filename
        moe_text = Paragraph(f"<b>MOE Document:</b> {moe_filename}", self.styles['CustomBody'])
        elements.append(moe_text)
        elements.append(Spacer(1, 0.2*inch))
        
        # Analysis date
        date_text = Paragraph(
            f"<b>Analysis Date:</b> {datetime.now().strftime('%B %d, %Y')}",
            self.styles['CustomBody']
        )
        elements.append(date_text)
        elements.append(Spacer(1, 1*inch))
        
        # Divider
        elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#667eea')))
        elements.append(Spacer(1, 0.5*inch))
        
        # Footer text
        footer = Paragraph(
            "This report was generated by an AI-powered compliance analysis system<br/>"
            "using RAG (Retrieval-Augmented Generation) technology",
            self.styles['CustomBody']
        )
        elements.append(footer)
        
        return elements
    
    def _create_executive_summary(self, summary):
        """Create executive summary section"""
        elements = []
        
        # Section header
        header = Paragraph("Executive Summary", self.styles['SectionHeader'])
        elements.append(header)
        
        # Summary text
        compliance_rate = summary.get('compliance_rate', 0)
        avg_score = summary.get('average_score', 0)
        total_findings = summary.get('total_findings', 0)
        
        summary_text = f"""
        This report presents the results of an automated compliance gap analysis of the 
        Maintenance Organization Exposition (MOE) against EASA Part-145 regulations. 
        The analysis identified <b>{total_findings} findings</b> across 
        <b>{summary.get('total_regulations', 0)} regulations</b>, with an average compliance 
        score of <b>{avg_score:.1f}%</b> and an overall compliance rate of <b>{compliance_rate:.1f}%</b>.
        """
        
        elements.append(Paragraph(summary_text, self.styles['CustomBody']))
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_summary_statistics(self, summary):
        """Create summary statistics table"""
        elements = []
        
        # Section header
        header = Paragraph("Summary Statistics", self.styles['SectionHeader'])
        elements.append(header)
        
        # Create table data
        data = [
            ['Metric', 'Value'],
            ['Total Regulations Analyzed', str(summary.get('total_regulations', 0))],
            ['Average Compliance Score', f"{summary.get('average_score', 0):.1f}%"],
            ['Compliance Rate', f"{summary.get('compliance_rate', 0):.1f}%"],
            ['Total Findings', str(summary.get('total_findings', 0))],
            ['', ''],
            ['Status Breakdown', ''],
            ['  Missing Procedures', str(summary.get('missing_count', 0))],
            ['  Non-Compliant', str(summary.get('non_compliant_count', 0))],
            ['  Partial Compliance', str(summary.get('partial_count', 0))],
            ['  Compliant', str(summary.get('compliant_count', 0))],
            ['', ''],
            ['Severity Breakdown', ''],
            ['  Critical', str(summary.get('critical_count', 0))],
            ['  Major', str(summary.get('major_count', 0))],
            ['  Minor', str(summary.get('minor_count', 0))],
        ]
        
        # Create table
        table = Table(data, colWidths=[4*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTNAME', (0, 6), (0, 6), 'Helvetica-Bold'),
            ('FONTNAME', (0, 12), (0, 12), 'Helvetica-Bold'),
            ('LEFTPADDING', (0, 7), (0, 10), 20),
            ('LEFTPADDING', (0, 13), (0, 15), 20),
        ]))
        
        elements.append(table)
        
        return elements
    
    def _create_detailed_findings(self, findings):
        """Create detailed findings section"""
        elements = []
        
        # Section header
        header = Paragraph("Detailed Findings", self.styles['SectionHeader'])
        elements.append(header)
        elements.append(Spacer(1, 0.2*inch))
        
        # Sort findings by severity and score
        severity_order = {'critical': 0, 'major': 1, 'minor': 2, 'none': 3}
        sorted_findings = sorted(
            findings,
            key=lambda x: (severity_order.get(x.get('severity', 'none'), 999), x.get('score', 0))
        )
        
        # Create findings
        for i, finding in enumerate(sorted_findings):
            if finding.get('status') == 'compliant':
                continue  # Skip compliant items in detailed section
            
            elements.extend(self._create_finding_entry(finding, i + 1))
            elements.append(Spacer(1, 0.2*inch))
            
            # Add page break every 3 findings
            if (i + 1) % 3 == 0 and i < len(sorted_findings) - 1:
                elements.append(PageBreak())
        
        return elements
    
    def _create_finding_entry(self, finding, number):
        """Create a single finding entry"""
        elements = []
        
        # Finding header
        reg_id = finding.get('regulation_id', 'Unknown')
        status = finding.get('status', 'unknown')
        severity = finding.get('severity', 'none')
        score = finding.get('score', 0)
        
        # Status color
        status_colors = {
            'missing': '#1f2937',
            'non-compliant': '#ef4444',
            'partial': '#f59e0b',
            'compliant': '#10b981'
        }
        status_color = status_colors.get(status, '#6b7280')
        
        # Header with regulation ID and status
        header_text = f"""
        <b>{number}. {reg_id}</b> - 
        <font color="{status_color}"><b>{status.upper().replace('-', ' ')}</b></font> 
        ({score}%)
        """
        if severity != 'none':
            header_text += f""" - <b>[{severity.upper()}]</b>"""
        
        elements.append(Paragraph(header_text, self.styles['CustomBody']))
        elements.append(Spacer(1, 0.1*inch))
        
        # Title
        if finding.get('regulation_title'):
            title_text = f"<i>{finding['regulation_title']}</i>"
            elements.append(Paragraph(title_text, self.styles['CustomBody']))
            elements.append(Spacer(1, 0.05*inch))
        
        # Explanation
        explanation = finding.get('explanation', 'No explanation available')
        elements.append(Paragraph(f"<b>Finding:</b> {explanation}", self.styles['CustomBody']))
        elements.append(Spacer(1, 0.05*inch))
        
        # Recommendation
        recommendation = finding.get('recommendation', 'No recommendation available')
        elements.append(Paragraph(f"<b>Recommendation:</b> {recommendation}", self.styles['CustomBody']))
        
        # Divider
        elements.append(Spacer(1, 0.1*inch))
        elements.append(HRFlowable(width="100%", thickness=1, color=colors.lightgrey))
        
        return elements


def main():
    """Command-line interface for PDF export"""
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python pdf_export.py <results_json_path> <output_pdf_path> [moe_filename]")
        sys.exit(1)
    
    results_path = sys.argv[1]
    output_path = sys.argv[2]
    moe_filename = sys.argv[3] if len(sys.argv) > 3 else None
    
    exporter = PDFExporter()
    
    try:
        exporter.generate_report(results_path, output_path, moe_filename)
        print(f"✓ PDF report generated successfully: {output_path}")
    except Exception as e:
        print(f"✗ Error generating PDF: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
