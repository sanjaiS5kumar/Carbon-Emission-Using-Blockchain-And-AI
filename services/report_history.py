"""
Report History & Comparison Service
Manages historical reports and provides comparison features
"""

import json
import os
from datetime import datetime
import pandas as pd


class ReportHistoryService:
    """Manages report history and comparisons"""

    def __init__(self):
        self.history_file = 'data/report_history.json'
        self.ensure_history_file()

    def ensure_history_file(self):
        """Ensure history file exists"""
        if not os.path.exists(self.history_file):
            os.makedirs(os.path.dirname(self.history_file), exist_ok=True)
            with open(self.history_file, 'w') as f:
                json.dump([], f)

    def save_report(self, company_name, report_data):
        """Save report to history"""
        history_entry = {
            'report_id': self._generate_report_id(),
            'company_name': company_name,
            'created_at': datetime.now().isoformat(),
            'month': datetime.now().strftime('%Y-%m'),
            'emission_amount': report_data.get('carbon_emission', 0),
            'carbon_credits': report_data.get('carbon_credits', 0),
            'activity_type': report_data.get('activity_type', 'General'),
            'location': report_data.get('location', ''),
            'risk_assessment': report_data.get('risk_assessment', 'medium'),
            'trend': report_data.get('trend_analysis', {}).get('trend', 'stable'),
            'pdf_path': report_data.get('pdf_path', '')
        }

        history = self._load_history()
        history.append(history_entry)
        self._save_history(history)

        return history_entry

    def get_company_history(self, company_name, limit=None):
        """Get all reports for a company"""
        history = self._load_history()
        company_reports = [h for h in history if h['company_name'] == company_name]
        company_reports.sort(key=lambda x: x['created_at'], reverse=True)

        if limit:
            return company_reports[:limit]

        return company_reports

    def get_month_comparison(self, company_name, months=6):
        """Get month-by-month comparison data"""
        reports = self.get_company_history(company_name, limit=months)

        if not reports:
            return None

        # Reverse to get chronological order
        reports.reverse()

        comparison = {
            'months': [r['month'] for r in reports],
            'emissions': [r['emission_amount'] for r in reports],
            'credits': [r['carbon_credits'] for r in reports],
            'trends': [r['trend'] for r in reports],
            'risk_levels': [r['risk_assessment'] for r in reports]
        }

        # Calculate changes
        if len(reports) > 1:
            latest = reports[-1]
            previous = reports[-2]

            emission_change = latest['emission_amount'] - previous['emission_amount']
            emission_change_pct = (emission_change / previous['emission_amount'] * 100) if previous['emission_amount'] > 0 else 0

            credit_change = latest['carbon_credits'] - previous['carbon_credits']

            comparison['changes'] = {
                'emission_absolute': emission_change,
                'emission_percentage': emission_change_pct,
                'credit_absolute': credit_change,
                'trend_direction': 'improving' if emission_change < 0 else 'worsening'
            }

        # Calculate statistics
        comparison['statistics'] = {
            'avg_emission': sum(comparison['emissions']) / len(comparison['emissions']),
            'max_emission': max(comparison['emissions']),
            'min_emission': min(comparison['emissions']),
            'total_credits': sum(comparison['credits']),
            'avg_credits': sum(comparison['credits']) / len(comparison['credits'])
        }

        return comparison

    def compare_two_periods(self, company_name, period1_month, period2_month):
        """Compare two specific periods"""
        history = self.get_company_history(company_name)

        period1 = next((h for h in history if h['month'] == period1_month), None)
        period2 = next((h for h in history if h['month'] == period2_month), None)

        if not period1 or not period2:
            return None

        comparison = {
            'period1': period1,
            'period2': period2,
            'differences': {
                'emission_change': period2['emission_amount'] - period1['emission_amount'],
                'emission_change_pct': ((period2['emission_amount'] - period1['emission_amount']) / period1['emission_amount'] * 100) if period1['emission_amount'] > 0 else 0,
                'credit_change': period2['carbon_credits'] - period1['carbon_credits'],
                'risk_improved': period2['risk_assessment'] < period1['risk_assessment']
            }
        }

        return comparison

    def get_trend_analysis(self, company_name):
        """Analyze trends over all history"""
        history = self.get_company_history(company_name)

        if len(history) < 2:
            return None

        # Sort chronologically
        history.sort(key=lambda x: x['created_at'])

        emissions = [h['emission_amount'] for h in history]

        # Calculate trend
        if len(emissions) > 1:
            # Simple linear regression
            x = list(range(len(emissions)))
            n = len(x)

            sum_x = sum(x)
            sum_y = sum(emissions)
            sum_xy = sum(x[i] * emissions[i] for i in range(n))
            sum_x2 = sum(xi**2 for xi in x)

            slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x**2) if (n * sum_x2 - sum_x**2) != 0 else 0

            trend = {
                'direction': 'increasing' if slope > 0 else 'decreasing',
                'slope': slope,
                'total_reports': len(history),
                'first_emission': emissions[0],
                'latest_emission': emissions[-1],
                'overall_change': emissions[-1] - emissions[0],
                'overall_change_pct': ((emissions[-1] - emissions[0]) / emissions[0] * 100) if emissions[0] > 0 else 0,
                'average_emission': sum(emissions) / len(emissions)
            }

            return trend

        return None

    def export_to_csv(self, company_name):
        """Export company history to CSV"""
        history = self.get_company_history(company_name)

        if not history:
            return None

        # Create DataFrame
        df = pd.DataFrame(history)

        # Create export filename
        filename = f"reports/history_{company_name.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

        # Save to CSV
        df.to_csv(filename, index=False)

        return filename

    def get_trend_analytics(self, company_name):
        """Get detailed trend analytics for a company"""
        reports = self.get_company_history(company_name)

        if not reports:
            return None

        # Prepare data
        emissions = [r['emission_amount'] for r in reports]
        credits = [r['carbon_credits'] for r in reports]
        dates = [r['created_at'] for r in reports]

        # Calculate trends
        analytics = {
            'total_reports': len(reports),
            'date_range': {
                'start': dates[-1] if dates else None,
                'end': dates[0] if dates else None
            },
            'emission_trends': {
                'current': emissions[0] if emissions else 0,
                'average': sum(emissions) / len(emissions) if emissions else 0,
                'max': max(emissions) if emissions else 0,
                'min': min(emissions) if emissions else 0,
                'trend': self._calculate_trend(emissions)
            },
            'credit_trends': {
                'total': sum(credits) if credits else 0,
                'average': sum(credits) / len(credits) if credits else 0,
                'max': max(credits) if credits else 0,
                'min': min(credits) if credits else 0
            },
            'performance': {
                'best_month': reports[emissions.index(min(emissions))]['month'] if emissions else None,
                'worst_month': reports[emissions.index(max(emissions))]['month'] if emissions else None,
                'improvement_rate': self._calculate_improvement_rate(emissions) if len(emissions) > 1 else 0
            },
            'projections': {
                'next_month': self._project_next_month(emissions) if len(emissions) >= 3 else None
            }
        }

        return analytics

    def _calculate_trend(self, values):
        """Calculate overall trend direction"""
        if len(values) < 2:
            return 'insufficient_data'

        # Simple linear regression
        n = len(values)
        x = list(range(n))
        y = values

        slope = (n * sum(x[i] * y[i] for i in range(n)) - sum(x) * sum(y)) / (n * sum(x[i]**2 for i in range(n)) - sum(x)**2)

        if slope > 0.05:
            return 'increasing'
        elif slope < -0.05:
            return 'decreasing'
        else:
            return 'stable'

    def _calculate_improvement_rate(self, emissions):
        """Calculate percentage improvement rate"""
        if len(emissions) < 2:
            return 0

        first = emissions[-1]  # oldest
        last = emissions[0]    # newest

        if first == 0:
            return 0

        return ((first - last) / first) * 100

    def _project_next_month(self, emissions):
        """Project next month's emission using simple moving average"""
        if len(emissions) < 3:
            return None

        # Use last 3 months average
        recent = emissions[:3]
        return sum(recent) / len(recent)

    def export_comparison_pdf(self, company_name, comparison_data):
        """Export comparison data as PDF report"""
        from reportlab.lib.pagesizes import letter, A4
        from reportlab.lib import colors
        from reportlab.lib.units import inch
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_CENTER, TA_LEFT

        filename = f'reports/{company_name}_comparison_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
        os.makedirs('reports', exist_ok=True)

        doc = SimpleDocTemplate(filename, pagesize=letter)
        story = []
        styles = getSampleStyleSheet()

        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a237e'),
            spaceAfter=30,
            alignment=TA_CENTER
        )

        story.append(Paragraph(f"Emission Comparison Report", title_style))
        story.append(Paragraph(f"Company: {company_name}", styles['Heading2']))
        story.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        story.append(Spacer(1, 0.5*inch))

        # Summary statistics
        if 'statistics' in comparison_data:
            stats = comparison_data['statistics']
            story.append(Paragraph("Summary Statistics", styles['Heading2']))

            stats_data = [
                ['Metric', 'Value'],
                ['Average Emission', f"{stats['avg_emission']:.2f} kg CO₂"],
                ['Maximum Emission', f"{stats['max_emission']:.2f} kg CO₂"],
                ['Minimum Emission', f"{stats['min_emission']:.2f} kg CO₂"],
                ['Total Credits', f"{stats['total_credits']:.2f}"],
                ['Average Credits', f"{stats['avg_credits']:.2f}"]
            ]

            stats_table = Table(stats_data, colWidths=[3*inch, 3*inch])
            stats_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            story.append(stats_table)
            story.append(Spacer(1, 0.3*inch))

        # Month-by-month data
        if 'months' in comparison_data and 'emissions' in comparison_data:
            story.append(Paragraph("Month-by-Month Analysis", styles['Heading2']))

            month_data = [['Month', 'Emission (kg CO₂)', 'Credits', 'Trend', 'Risk']]
            for i in range(len(comparison_data['months'])):
                month_data.append([
                    comparison_data['months'][i],
                    f"{comparison_data['emissions'][i]:.2f}",
                    f"{comparison_data['credits'][i]:.2f}",
                    comparison_data['trends'][i],
                    comparison_data['risk_levels'][i]
                ])

            month_table = Table(month_data)
            month_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1a237e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.lightgrey),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            story.append(month_table)

        # Build PDF
        doc.build(story)

        return filename

    def get_all_companies(self):
        """Get list of all companies with reports"""
        history = self._load_history()
        companies = list(set(h['company_name'] for h in history))
        return companies

    def get_dashboard_stats(self):
        """Get overall statistics for dashboard"""
        history = self._load_history()

        if not history:
            return {
                'total_reports': 0,
                'total_companies': 0,
                'total_emissions': 0,
                'total_credits': 0
            }

        return {
            'total_reports': len(history),
            'total_companies': len(set(h['company_name'] for h in history)),
            'total_emissions': sum(h['emission_amount'] for h in history),
            'total_credits': sum(h['carbon_credits'] for h in history),
            'recent_reports': sorted(history, key=lambda x: x['created_at'], reverse=True)[:5]
        }

    def _generate_report_id(self):
        """Generate unique report ID"""
        import hashlib
        timestamp = datetime.now().isoformat()
        return hashlib.md5(timestamp.encode()).hexdigest()[:10].upper()

    def _load_history(self):
        """Load history from file"""
        try:
            with open(self.history_file, 'r') as f:
                return json.load(f)
        except:
            return []

    def _save_history(self, history):
        """Save history to file"""
        with open(self.history_file, 'w') as f:
            json.dump(history, f, indent=2)


# Singleton instance
report_history = ReportHistoryService()

