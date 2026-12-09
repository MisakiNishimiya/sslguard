"""
SSLGuard Reports
Generates CSV and PDF remediation reports.
"""

import csv
import io
import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from models import Domain, Scan


class ReportGenerator:
    """Generates remediation reports in CSV and PDF formats"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
    
    def generate_csv_report(self):
        """Generate CSV remediation report for all domains"""
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header
        writer.writerow([
            'Domain',
            'Port',
            'Owner',
            'Issue',
            'Status',
            'Recommended Action'
        ])
        
        # Get all domains with their latest scans
        domains = Domain.query.all()
        
        for domain in domains:
            latest_scan = domain.get_latest_scan()
            
            if not latest_scan:
                # No scan data
                writer.writerow([
                    domain.hostname,
                    domain.port,
                    domain.owner,
                    'No scan data',
                    'Unknown',
                    'Run a scan first'
                ])
                continue
            
            if latest_scan.error:
                # Scan failed
                writer.writerow([
                    domain.hostname,
                    domain.port,
                    domain.owner,
                    'Scan error',
                    'Failed',
                    f'Investigate: {latest_scan.error}'
                ])
                continue
            
            # Check each issue
            issues = self._get_issues(latest_scan)
            
            if not issues:
                writer.writerow([
                    domain.hostname,
                    domain.port,
                    domain.owner,
                    'None',
                    'Valid',
                    'No action required'
                ])
            else:
                for issue, action in issues:
                    writer.writerow([
                        domain.hostname,
                        domain.port,
                        domain.owner,
                        issue,
                        'Issues Found',
                        action
                    ])
        
        return output.getvalue()
    
    def generate_pdf_report(self):
        """Generate PDF remediation report for all domains"""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        
        # Add logo at top
        try:
            logo_path = os.path.join(os.path.dirname(__file__), 'static', 'images', 'logo.png')
            if os.path.exists(logo_path):
                # Constrain logo to max 2 inches wide and 0.8 inches tall
                from reportlab.lib.utils import ImageReader
                img = ImageReader(logo_path)
                img_width, img_height = img.getSize()
                aspect = img_height / float(img_width)
                
                # Set max dimensions
                max_width = 2*inch
                max_height = 0.8*inch
                
                # Calculate dimensions maintaining aspect ratio
                if aspect * max_width <= max_height:
                    display_width = max_width
                    display_height = aspect * max_width
                else:
                    display_height = max_height
                    display_width = max_height / aspect
                
                logo_img = Image(logo_path, width=display_width, height=display_height)
                story.append(logo_img)
                story.append(Spacer(1, 0.3*inch))
            else:
                # Fallback if logo not found
                title_style = ParagraphStyle(
                    'LogoFallback',
                    parent=self.styles['Heading1'],
                    fontSize=24,
                    textColor=colors.HexColor('#003366'),
                    spaceAfter=20,
                    alignment=1
                )
                story.append(Paragraph('SSLGuard - TLS Certificate Monitoring', title_style))
                story.append(Spacer(1, 0.2*inch))
        except Exception as e:
            print(f"Warning: Could not load logo: {e}")
            story.append(Spacer(1, 0.2*inch))
        
        # Generated date
        date_text = f'Generated: {datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")}'
        story.append(Paragraph(date_text, self.styles['Normal']))
        story.append(Spacer(1, 0.5*inch))
        
        # Get all domains
        domains = Domain.query.all()
        
        if not domains:
            story.append(Paragraph('No domains configured.', self.styles['Normal']))
        else:
            # Build table data
            table_data = [['Domain', 'Port', 'Owner', 'Issue', 'Status', 'Action']]
            
            for domain in domains:
                latest_scan = domain.get_latest_scan()
                
                if not latest_scan:
                    table_data.append([
                        domain.hostname,
                        str(domain.port),
                        domain.owner,
                        'No scan data',
                        'Unknown',
                        'Run a scan'
                    ])
                elif latest_scan.error:
                    table_data.append([
                        domain.hostname,
                        str(domain.port),
                        domain.owner,
                        'Scan error',
                        'Failed',
                        latest_scan.error[:30] + '...'
                    ])
                else:
                    issues = self._get_issues(latest_scan)
                    
                    if not issues:
                        table_data.append([
                            domain.hostname,
                            str(domain.port),
                            domain.owner,
                            'None',
                            'Valid',
                            'No action'
                        ])
                    else:
                        for idx, (issue, action) in enumerate(issues):
                            if idx == 0:
                                table_data.append([
                                    domain.hostname,
                                    str(domain.port),
                                    domain.owner,
                                    issue,
                                    'Issues',
                                    action[:30] + '...'
                                ])
                            else:
                                table_data.append(['', '', '', issue, '', action[:30] + '...'])
            
            # Create table
            table = Table(table_data, colWidths=[1.2*inch, 0.5*inch, 1*inch, 1.3*inch, 0.7*inch, 1.3*inch])
            
            # Style table
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
            ]))
            
            story.append(table)
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    
    def generate_domain_csv_report(self, domain_id):
        """Generate CSV report for a single domain with scan history"""
        domain = Domain.query.get(domain_id)
        if not domain:
            return None
        
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Header section
        writer.writerow(['SSLGuard - Domain Report'])
        writer.writerow(['Domain', domain.hostname])
        writer.writerow(['Port', domain.port])
        writer.writerow(['Owner', domain.owner])
        writer.writerow(['Added', domain.created_at.strftime('%Y-%m-%d %H:%M UTC')])
        writer.writerow(['Report Generated', datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')])
        writer.writerow([])  # Empty row
        
        # Latest scan status
        latest_scan = domain.get_latest_scan()
        writer.writerow(['Current Status'])
        writer.writerow(['Status', 'Details'])
        
        if not latest_scan:
            writer.writerow(['No Scan Data', 'Domain has not been scanned yet'])
        elif latest_scan.error:
            writer.writerow(['Scan Error', latest_scan.error])
        else:
            status = latest_scan.expiry_status or 'Valid'
            writer.writerow(['Certificate Status', status])
            writer.writerow(['Valid From', latest_scan.valid_from.strftime('%Y-%m-%d %H:%M UTC') if latest_scan.valid_from else 'N/A'])
            writer.writerow(['Valid To', latest_scan.valid_to.strftime('%Y-%m-%d %H:%M UTC') if latest_scan.valid_to else 'N/A'])
            writer.writerow(['Issuer', latest_scan.issuer or 'Unknown'])
            writer.writerow(['Subject', latest_scan.subject or 'Unknown'])
            writer.writerow(['Chain Status', latest_scan.chain_status or 'Unknown'])
            writer.writerow(['Hostname Valid', 'Yes' if latest_scan.hostname_valid else 'No'])
        
        writer.writerow([])  # Empty row
        
        # Issues and recommendations
        writer.writerow(['Issues and Recommendations'])
        if latest_scan and not latest_scan.error:
            issues = self._get_issues(latest_scan)
            if issues:
                writer.writerow(['Issue', 'Recommended Action'])
                for issue, action in issues:
                    writer.writerow([issue, action])
            else:
                writer.writerow(['No Issues Found', 'Certificate is valid and properly configured'])
        else:
            writer.writerow(['Unable to determine issues', 'Run a successful scan first'])
        
        writer.writerow([])  # Empty row
        
        # Scan history
        scans = Scan.query.filter_by(domain_id=domain.id).order_by(Scan.scan_time.desc()).limit(10).all()
        writer.writerow(['Recent Scan History (Last 10)'])
        writer.writerow(['Scan Time', 'Status', 'Expiry Status', 'Valid To', 'Error'])
        
        for scan in scans:
            writer.writerow([
                scan.scan_time.strftime('%Y-%m-%d %H:%M UTC'),
                'Success' if not scan.error else 'Failed',
                scan.expiry_status or 'N/A',
                scan.valid_to.strftime('%Y-%m-%d') if scan.valid_to else 'N/A',
                scan.error or ''
            ])
        
        return output.getvalue()
    
    def generate_domain_pdf_report(self, domain_id):
        """Generate PDF report for a single domain with scan history"""
        domain = Domain.query.get(domain_id)
        if not domain:
            return None
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter)
        story = []
        
        # Add logo at top
        try:
            logo_path = os.path.join(os.path.dirname(__file__), 'static', 'images', 'logo.png')
            if os.path.exists(logo_path):
                # Constrain logo to max 2 inches wide and 0.8 inches tall
                from reportlab.lib.utils import ImageReader
                img = ImageReader(logo_path)
                img_width, img_height = img.getSize()
                aspect = img_height / float(img_width)
                
                # Set max dimensions
                max_width = 2*inch
                max_height = 0.8*inch
                
                # Calculate dimensions maintaining aspect ratio
                if aspect * max_width <= max_height:
                    display_width = max_width
                    display_height = aspect * max_width
                else:
                    display_height = max_height
                    display_width = max_height / aspect
                
                logo_img = Image(logo_path, width=display_width, height=display_height)
                story.append(logo_img)
                story.append(Spacer(1, 0.2*inch))
            else:
                # Fallback if logo not found
                title_style = ParagraphStyle(
                    'LogoFallback',
                    parent=self.styles['Heading1'],
                    fontSize=24,
                    textColor=colors.HexColor('#003366'),
                    spaceAfter=20,
                    alignment=1
                )
                story.append(Paragraph('SSLGuard - TLS Certificate Monitoring', title_style))
                story.append(Spacer(1, 0.2*inch))
        except Exception as e:
            print(f"Warning: Could not load logo: {e}")
            story.append(Spacer(1, 0.2*inch))
        
        # Title
        title_style = ParagraphStyle(
            'ReportTitle',
            parent=self.styles['Heading1'],
            fontSize=18,
            textColor=colors.HexColor('#003366'),
            spaceAfter=10
        )
        story.append(Paragraph('Domain Certificate Report', title_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Domain info table
        domain_info = [
            ['Domain:', domain.hostname],
            ['Port:', str(domain.port)],
            ['Owner:', domain.owner],
            ['Added:', domain.created_at.strftime('%Y-%m-%d %H:%M UTC')],
            ['Report Generated:', datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')]
        ]
        
        info_table = Table(domain_info, colWidths=[2*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey)
        ]))
        story.append(info_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Current Status Section
        story.append(Paragraph('Current Certificate Status', self.styles['Heading2']))
        story.append(Spacer(1, 0.1*inch))
        
        latest_scan = domain.get_latest_scan()
        
        if not latest_scan:
            story.append(Paragraph('No scan data available. Domain has not been scanned yet.', self.styles['Normal']))
        elif latest_scan.error:
            error_style = ParagraphStyle('Error', parent=self.styles['Normal'], textColor=colors.red)
            story.append(Paragraph(f'<b>Scan Error:</b> {latest_scan.error}', error_style))
        else:
            # Use Paragraph objects for long text fields to enable wrapping
            normal_style = self.styles['Normal']
            small_style = ParagraphStyle('Small', parent=normal_style, fontSize=8)
            
            status_data = [
                ['Certificate Status:', Paragraph(latest_scan.expiry_status or 'Valid', small_style)],
                ['Valid From:', Paragraph(latest_scan.valid_from.strftime('%Y-%m-%d %H:%M UTC') if latest_scan.valid_from else 'N/A', small_style)],
                ['Valid To:', Paragraph(latest_scan.valid_to.strftime('%Y-%m-%d %H:%M UTC') if latest_scan.valid_to else 'N/A', small_style)],
                ['Issuer:', Paragraph(latest_scan.issuer or 'Unknown', small_style)],
                ['Subject:', Paragraph(latest_scan.subject or 'Unknown', small_style)],
                ['Chain Status:', Paragraph(latest_scan.chain_status or 'Unknown', small_style)],
                ['Hostname Valid:', Paragraph('Yes' if latest_scan.hostname_valid else 'No', small_style)]
            ]
            
            status_table = Table(status_data, colWidths=[1.5*inch, 4.5*inch])
            status_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f0f0')),
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (0, -1), 9),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                ('TOPPADDING', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey)
            ]))
            story.append(status_table)
        
        story.append(Spacer(1, 0.3*inch))
        
        # Issues and Recommendations
        story.append(Paragraph('Issues and Recommendations', self.styles['Heading2']))
        story.append(Spacer(1, 0.1*inch))
        
        if latest_scan and not latest_scan.error:
            issues = self._get_issues(latest_scan)
            if issues:
                small_style = ParagraphStyle('Small', parent=self.styles['Normal'], fontSize=9)
                issue_data = [['Issue', 'Recommended Action']]
                for issue, action in issues:
                    issue_data.append([
                        Paragraph(issue, small_style),
                        Paragraph(action, small_style)
                    ])
                
                issue_table = Table(issue_data, colWidths=[2.5*inch, 3.5*inch])
                issue_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc3545')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (0, 0), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f8f8')])
                ]))
                story.append(issue_table)
            else:
                story.append(Paragraph('No issues found. Certificate is valid and properly configured.', self.styles['Normal']))
        else:
            story.append(Paragraph('Unable to determine issues. Run a successful scan first.', self.styles['Normal']))
        
        story.append(Spacer(1, 0.3*inch))
        
        # Scan History
        story.append(Paragraph('Recent Scan History', self.styles['Heading2']))
        story.append(Spacer(1, 0.1*inch))
        
        scans = Scan.query.filter_by(domain_id=domain.id).order_by(Scan.scan_time.desc()).limit(10).all()
        
        if scans:
            small_style = ParagraphStyle('SmallHistory', parent=self.styles['Normal'], fontSize=7)
            history_data = [['Scan Time', 'Status', 'Expiry Status', 'Valid To', 'Error']]
            for scan in scans:
                error_text = ''
                if scan.error:
                    error_text = scan.error[:30] + '...' if len(scan.error) > 30 else scan.error
                
                history_data.append([
                    Paragraph(scan.scan_time.strftime('%Y-%m-%d<br/>%H:%M'), small_style),
                    Paragraph('Success' if not scan.error else 'Failed', small_style),
                    Paragraph(scan.expiry_status or 'N/A', small_style),
                    Paragraph(scan.valid_to.strftime('%Y-%m-%d') if scan.valid_to else 'N/A', small_style),
                    Paragraph(error_text, small_style)
                ])
            
            history_table = Table(history_data, colWidths=[1*inch, 0.7*inch, 1*inch, 0.8*inch, 2.5*inch])
            history_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#003366')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 8),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
            ]))
            story.append(history_table)
        else:
            story.append(Paragraph('No scan history available.', self.styles['Normal']))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        return buffer.getvalue()
    
    def _get_issues(self, scan):
        """Extract issues from a scan result"""
        issues = []
        
        # Expiry issues
        if scan.expiry_status == 'Expired':
            issues.append(('Certificate Expired', 'Renew the certificate immediately'))
        elif scan.expiry_status == 'Expiring Soon':
            days = (scan.valid_to - datetime.utcnow()).days if scan.valid_to else 0
            issues.append(('Certificate Expiring Soon', f'Renew the certificate (expires in {days} days)'))
        
        # Chain issues
        if scan.chain_status == 'Self-signed':
            issues.append(('Self-signed Certificate', 'Replace with a CA-signed certificate'))
        elif scan.chain_status == 'Untrusted Root':
            issues.append(('Untrusted Root CA', 'Install the full certificate chain'))
        elif scan.chain_status == 'Incomplete':
            issues.append(('Incomplete Chain', 'Install all intermediate certificates'))
        
        # Hostname issues
        if not scan.hostname_valid:
            issues.append(('Hostname Mismatch', 'Reissue the certificate with the correct domain name'))
        
        return issues
