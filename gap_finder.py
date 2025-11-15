"""
Gap Finder Module
Identifies and categorizes compliance gaps
"""

from typing import Dict, List
import json


class GapFinder:
    """Analyzes and categorizes compliance gaps"""
    
    def __init__(self):
        self.severity_levels = ['critical', 'major', 'minor', 'none']
        self.status_types = ['missing', 'non-compliant', 'partial', 'compliant']
    
    def categorize_findings(self, results: List[Dict]) -> Dict:
        """
        Categorize findings by status and severity
        
        Args:
            results: List of analysis results
            
        Returns:
            Categorized findings dictionary
        """
        categorized = {
            'missing': [],
            'non_compliant': [],
            'partial': [],
            'compliant': [],
            'by_severity': {
                'critical': [],
                'major': [],
                'minor': []
            }
        }
        
        for result in results:
            status = result['status']
            severity = result['severity']
            
            # Categorize by status
            if status == 'missing':
                categorized['missing'].append(result)
            elif status == 'non-compliant':
                categorized['non_compliant'].append(result)
            elif status == 'partial':
                categorized['partial'].append(result)
            else:
                categorized['compliant'].append(result)
            
            # Categorize by severity
            if severity in ['critical', 'major', 'minor']:
                categorized['by_severity'][severity].append(result)
        
        return categorized
    
    def generate_summary(self, results: List[Dict]) -> Dict:
        """
        Generate summary statistics
        
        Args:
            results: List of analysis results
            
        Returns:
            Summary statistics dictionary
        """
        total_regulations = len(results)
        
        if total_regulations == 0:
            return {
                'total_regulations': 0,
                'average_score': 0,
                'total_findings': 0,
                'missing_count': 0,
                'non_compliant_count': 0,
                'partial_count': 0,
                'compliant_count': 0,
                'critical_count': 0,
                'major_count': 0,
                'minor_count': 0,
                'compliance_rate': 0
            }
        
        total_score = sum(r['score'] for r in results)
        average_score = total_score / total_regulations
        
        missing_count = sum(1 for r in results if r['status'] == 'missing')
        non_compliant_count = sum(1 for r in results if r['status'] == 'non-compliant')
        partial_count = sum(1 for r in results if r['status'] == 'partial')
        compliant_count = sum(1 for r in results if r['status'] == 'compliant')
        
        critical_count = sum(1 for r in results if r['severity'] == 'critical')
        major_count = sum(1 for r in results if r['severity'] == 'major')
        minor_count = sum(1 for r in results if r['severity'] == 'minor')
        
        total_findings = missing_count + non_compliant_count + partial_count
        compliance_rate = (compliant_count / total_regulations) * 100 if total_regulations > 0 else 0
        
        return {
            'total_regulations': total_regulations,
            'average_score': round(average_score, 2),
            'total_findings': total_findings,
            'missing_count': missing_count,
            'non_compliant_count': non_compliant_count,
            'partial_count': partial_count,
            'compliant_count': compliant_count,
            'critical_count': critical_count,
            'major_count': major_count,
            'minor_count': minor_count,
            'compliance_rate': round(compliance_rate, 2)
        }
    
    def filter_findings(self, results: List[Dict], 
                       status_filter: List[str] = None,
                       severity_filter: List[str] = None,
                       min_score: int = None,
                       max_score: int = None) -> List[Dict]:
        """
        Filter findings based on criteria
        
        Args:
            results: List of analysis results
            status_filter: List of statuses to include
            severity_filter: List of severities to include
            min_score: Minimum score threshold
            max_score: Maximum score threshold
            
        Returns:
            Filtered results list
        """
        filtered = results
        
        if status_filter:
            filtered = [r for r in filtered if r['status'] in status_filter]
        
        if severity_filter:
            filtered = [r for r in filtered if r['severity'] in severity_filter]
        
        if min_score is not None:
            filtered = [r for r in filtered if r['score'] >= min_score]
        
        if max_score is not None:
            filtered = [r for r in filtered if r['score'] <= max_score]
        
        return filtered
    
    def sort_findings(self, results: List[Dict], 
                     sort_by: str = 'score',
                     ascending: bool = True) -> List[Dict]:
        """
        Sort findings
        
        Args:
            results: List of analysis results
            sort_by: Field to sort by ('score', 'severity', 'status', 'regulation_id')
            ascending: Sort order
            
        Returns:
            Sorted results list
        """
        if sort_by == 'severity':
            severity_order = {'critical': 0, 'major': 1, 'minor': 2, 'none': 3}
            return sorted(results, 
                         key=lambda x: severity_order.get(x['severity'], 999),
                         reverse=not ascending)
        
        elif sort_by == 'status':
            status_order = {'missing': 0, 'non-compliant': 1, 'partial': 2, 'compliant': 3}
            return sorted(results,
                         key=lambda x: status_order.get(x['status'], 999),
                         reverse=not ascending)
        
        else:
            return sorted(results,
                         key=lambda x: x.get(sort_by, 0),
                         reverse=not ascending)
    
    def get_priority_findings(self, results: List[Dict], limit: int = 10) -> List[Dict]:
        """
        Get highest priority findings (critical/major with lowest scores)
        
        Args:
            results: List of analysis results
            limit: Maximum number of findings to return
            
        Returns:
            Priority findings list
        """
        # Filter for critical and major findings
        priority = [r for r in results if r['severity'] in ['critical', 'major']]
        
        # Sort by severity (critical first) then by score (lowest first)
        severity_order = {'critical': 0, 'major': 1}
        priority.sort(key=lambda x: (severity_order[x['severity']], x['score']))
        
        return priority[:limit]
    
    def generate_gap_report(self, results: List[Dict]) -> Dict:
        """
        Generate comprehensive gap report
        
        Args:
            results: List of analysis results
            
        Returns:
            Complete gap report dictionary
        """
        summary = self.generate_summary(results)
        categorized = self.categorize_findings(results)
        priority = self.get_priority_findings(results)
        
        return {
            'summary': summary,
            'categorized_findings': categorized,
            'priority_findings': priority,
            'all_findings': results
        }
    
    def save_report(self, report: Dict, output_path: str):
        """
        Save gap report to JSON file
        
        Args:
            report: Gap report dictionary
            output_path: Path to save the report
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            raise Exception(f"Error saving report: {str(e)}")


if __name__ == "__main__":
    print("Gap Finder Module Ready")
