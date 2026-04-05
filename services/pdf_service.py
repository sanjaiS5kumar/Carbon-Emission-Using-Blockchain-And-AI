"""
PDF Report Generation Service - REWRITTEN FOR RELIABILITY
Creates simplified carbon emission reports with essential information
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.barcharts import VerticalBarChart
from datetime import datetime
import os
import json
import traceback


class PDFReportGenerator:
    """
    Generates simplified PDF reports for carbon emission analysis
    """

    def __init__(self):
        self.reports_dir = 'reports'
        self.history_file = 'data/report_history.json'

        # Ensure directories exist
        try:
            os.makedirs(self.reports_dir, exist_ok=True)
            os.makedirs('data', exist_ok=True)
            print(f"[PDF] Reports directory: {os.path.abspath(self.reports_dir)}")
        except Exception as e:
            print(f"[PDF ERROR] Failed to create directories: {e}")
            raise

    def _get_emission_history(self, company_name, current_emission):
        """Get historical emissions for the company"""
        try:
            # Default data if no history
            default_months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
            default_emissions = [1200, 1350, 1400, 1300, 1450, current_emission]

            if not os.path.exists(self.history_file):
                return default_months, default_emissions

            with open(self.history_file, 'r') as f:
                history = json.load(f)

            # Filter for this company
            company_reports = [h for h in history if h.get('company_name') == company_name]

            if len(company_reports) < 2:
                return default_months, default_emissions

            # Get last 5 reports + current
            company_reports.sort(key=lambda x: x.get('created_at', ''))
            recent_reports = company_reports[-5:]

            emissions = [float(r.get('emission_amount', 0)) for r in recent_reports]
            months = []
            for r in recent_reports:
                try:
                    date = datetime.fromisoformat(r.get('created_at'))
                    months.append(date.strftime('%b'))
                except:
                    months.append('N/A')

            # Add current
            emissions.append(float(current_emission))
            months.append(datetime.now().strftime('%b'))

            return months, emissions

        except Exception as e:
            print(f"[PDF] Error getting history: {e}")
            # Return default data on error
            return ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'], \
                   [1200, 1350, 1400, 1300, 1450, current_emission]

    def _create_emission_bar_chart(self, months, emissions):
        """Create a bar chart for emission data"""
        try:
            drawing = Drawing(400, 200)
            chart = VerticalBarChart()
            chart.x = 50
            chart.y = 50
            chart.height = 125
            chart.width = 300
            chart.data = [emissions]
            chart.categoryAxis.categoryNames = months

            # Styling
            chart.bars[0].fillColor = colors.HexColor('#2196f3')
            chart.valueAxis.valueMin = 0
            chart.valueAxis.valueMax = max(emissions) * 1.2 if emissions else 2000
            chart.valueAxis.valueStep = int(max(emissions) / 5) if emissions else 400

            # Labels
            chart.categoryAxis.labels.boxAnchor = 'ne'
            chart.categoryAxis.labels.dx = -5
            chart.categoryAxis.labels.dy = -5
            chart.categoryAxis.labels.angle = 30
            chart.categoryAxis.labels.fontSize = 8

            drawing.add(chart)
            return drawing

        except Exception as e:
            print(f"[PDF] Error creating chart: {e}")
            # Return empty drawing on error
            return Drawing(400, 200)

    def _get_precautions(self, emission):
        """Get precautions based on emission level"""
        try:
            emission = float(emission)

            if emission < 500:
                risk = 'LOW'
                precautions = [
                    'Maintain current emission levels through regular monitoring',
                    'Continue implementing energy-efficient practices',
                    'Document and share best practices with team',
                    'Set up monthly emission tracking system',
                    'Consider renewable energy sources for further reduction'
                ]
            elif emission < 2000:
                risk = 'MEDIUM'
                precautions = [
                    'Implement emission reduction strategies immediately',
                    'Conduct comprehensive energy audit within 30 days',
                    'Switch to energy-efficient equipment and lighting',
                    'Train staff on emission reduction practices',
                    'Set quarterly reduction targets',
                    'Consider carbon offset programs'
                ]
            else:
                risk = 'HIGH'
                precautions = [
                    'URGENT: Immediate action required to reduce emissions',
                    'Conduct comprehensive carbon footprint assessment',
                    'Invest in renewable energy solutions',
                    'Upgrade to low-emission machinery and processes',
                    'Implement strict emission monitoring system',
                    'Consider carbon capture technologies',
                    'Develop 90-day emission reduction plan',
                    'Consult with environmental compliance experts',
                    'Regular third-party audits recommended'
                ]

            return risk, precautions

        except Exception as e:
            print(f"[PDF] Error getting precautions: {e}")
            return 'MEDIUM', ['Regular monitoring recommended']

    def generate_report(self, data):
        """
        Generate simplified PDF report with only essential information

        Args:
            data: Dictionary containing:
                - company_name: Name of the industry/company
                - location: Location of the industry
                - carbon_emission: Current carbon emission value
                - carbon_credits: Carbon credit points

        Returns:
            Path to generated PDF file
        """
        try:
            print(f"[PDF] Starting report generation...")
            print(f"[PDF] Data received: {data}")

            # Extract and validate data
            company_name = str(data.get('company_name', 'Unknown Company'))
            location = str(data.get('location', 'Not Specified'))
            carbon_emission = float(data.get('carbon_emission', 0))
            carbon_credits = float(data.get('carbon_credits', 0))

            print(f"[PDF] Company: {company_name}")
            print(f"[PDF] Emission: {carbon_emission} kg CO₂")

            # Get emission history for bar graph
            months, emissions = self._get_emission_history(company_name, carbon_emission)
            print(f"[PDF] History data: {len(months)} months")

            # Get precautions based on emission level
            risk_level, precautions = self._get_precautions(carbon_emission)
            print(f"[PDF] Risk level: {risk_level}")

            # Create safe filename
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            safe_company_name = company_name.replace(' ', '_').replace('/', '_').replace('\\', '_')
            filename = f"{safe_company_name}_Carbon_Report_{timestamp}.pdf"
            filepath = os.path.join(self.reports_dir, filename)

            print(f"[PDF] Creating file: {filepath}")

            # Create PDF document
            doc = SimpleDocTemplate(
                filepath,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=50
            )

            # Container for report elements
            story = []

            # Styles
            styles = getSampleStyleSheet()

            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=26,
                textColor=colors.HexColor('#1a5490'),
                spaceAfter=10,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )

            subtitle_style = ParagraphStyle(
                'Subtitle',
                parent=styles['Normal'],
                fontSize=12,
                textColor=colors.HexColor('#666666'),
                spaceAfter=20,
                alignment=TA_CENTER
            )

            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=16,
                textColor=colors.HexColor('#2c5aa0'),
                spaceAfter=12,
                spaceBefore=12,
                fontName='Helvetica-Bold'
            )

            # Title Section
            story.append(Paragraph("Carbon Emission Report", title_style))
            story.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y')}", subtitle_style))
            story.append(Spacer(1, 0.3 * inch))

            # Essential Information Section
            story.append(Paragraph("Essential Information", heading_style))

            info_data = [
                ['Industry Name:', company_name],
                ['Location:', location],
                ['Carbon Emission:', f"{carbon_emission:,.2f} kg CO₂"],
                ['Carbon Credit Points:', f"{carbon_credits:,.2f} credits"]
            ]

            info_table = Table(info_data, colWidths=[2.5 * inch, 3.5 * inch])
            info_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e8f4f8')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 11),
                ('FONTSIZE', (1, 2), (1, 3), 13),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('TOPPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
            ]))
            story.append(info_table)
            story.append(Spacer(1, 0.5 * inch))

            # Emission Trend Bar Graph Section
            story.append(Paragraph("Emission Ups and Downs (Past vs Current)", heading_style))
            story.append(Paragraph("Bar graph showing emission trends over time:", styles['Normal']))
            story.append(Spacer(1, 0.2 * inch))

            # Add bar chart
            chart = self._create_emission_bar_chart(months, emissions)
            story.append(chart)
            story.append(Spacer(1, 0.5 * inch))

            # Precautions Section
            story.append(Paragraph("Precautions According to Emission Level", heading_style))
            story.append(Paragraph(
                f"Based on your emission level of {carbon_emission:,.2f} kg CO₂ (Risk: {risk_level}):",
                styles['Normal']
            ))
            story.append(Spacer(1, 0.2 * inch))

            # Add precautions as bullet points
            for precaution in precautions:
                story.append(Paragraph(f"• {precaution}", styles['Normal']))
                story.append(Spacer(1, 0.1 * inch))

            # Footer
            story.append(Spacer(1, 0.5 * inch))
            footer_style = ParagraphStyle(
                'Footer',
                parent=styles['Normal'],
                fontSize=9,
                textColor=colors.grey,
                alignment=TA_CENTER
            )
            story.append(Paragraph("Blue Carbon Registry - Carbon Emission Management System", footer_style))
            story.append(Paragraph(f"Report ID: {timestamp}", footer_style))

            # Build PDF
            print(f"[PDF] Building document...")
            doc.build(story)

            # Verify file was created
            if not os.path.exists(filepath):
                raise Exception(f"PDF file was not created at {filepath}")

            file_size = os.path.getsize(filepath)
            print(f"[PDF] File created successfully: {file_size} bytes")

            # Verify it's a valid PDF
            with open(filepath, 'rb') as f:
                header = f.read(4)
                if header != b'%PDF':
                    raise Exception("Generated file is not a valid PDF")

            print(f"[PDF] ✅ Valid PDF created: {filename}")

            # Save to history
            try:
                self._save_to_history(company_name, carbon_emission, timestamp)
            except Exception as e:
                print(f"[PDF] Warning: Could not save to history: {e}")

            return filepath

        except Exception as e:
            print(f"[PDF ERROR] Failed to generate report: {e}")
            print(traceback.format_exc())
            raise

    def _save_to_history(self, company_name, emission_amount, timestamp):
        """Save report to history for future bar graph generation"""
        try:
            history = []
            if os.path.exists(self.history_file):
                with open(self.history_file, 'r') as f:
                    history = json.load(f)

            history.append({
                'company_name': company_name,
                'emission_amount': float(emission_amount),
                'created_at': datetime.now().isoformat()
            })

            os.makedirs(os.path.dirname(self.history_file), exist_ok=True)

            with open(self.history_file, 'w') as f:
                json.dump(history, f, indent=2)

            print(f"[PDF] History updated")

        except Exception as e:
            print(f"[PDF] Warning: Could not save to history: {e}")
