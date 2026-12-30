from reportlab.lib.pagesizes import letter, A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.platypus import Frame, PageTemplate
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from datetime import datetime
import logging
from typing import Dict, List, Optional
import os

logger = logging.getLogger(__name__)

class PDFReportGenerator:
    """
    Tạo báo cáo PDF chuyên nghiệp cho kết quả phân tích mã độc
    """
    
    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Styles
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Thiết lập các custom styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle style
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#444444'),
            spaceAfter=20,
            spaceBefore=15,
            fontName='Helvetica-Bold'
        ))
        
        # Section header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading3'],
            fontSize=14,
            textColor=colors.HexColor('#0066cc'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Alert style (for warnings)
        self.styles.add(ParagraphStyle(
            name='Alert',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=colors.HexColor('#721c24'),
            backColor=colors.HexColor('#f8d7da'),
            borderColor=colors.HexColor('#f5c6cb'),
            borderWidth=1,
            borderPadding=10,
            spaceAfter=12
        ))
    
    def generate_report(
        self,
        analysis_result: Dict,
        file_name: str,
        output_filename: Optional[str] = None
    ) -> str:
        """
        Tạo báo cáo PDF đầy đủ
        
        Args:
            analysis_result: Kết quả phân tích
            file_name: Tên file được phân tích
            output_filename: Tên file PDF output (optional)
            
        Returns:
            Đường dẫn đến file PDF được tạo
        """
        try:
            # Tạo tên file output
            if not output_filename:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                safe_filename = "".join(c for c in file_name if c.isalnum() or c in (' ', '-', '_'))[:50]
                output_filename = f"report_{safe_filename}_{timestamp}.pdf"
            
            output_path = os.path.join(self.output_dir, output_filename)
            
            # Tạo document
            doc = SimpleDocTemplate(
                output_path,
                pagesize=letter,
                rightMargin=0.75*inch,
                leftMargin=0.75*inch,
                topMargin=1*inch,
                bottomMargin=0.75*inch
            )
            
            # Build content
            story = []
            
            # Cover page
            story.extend(self._create_cover_page(file_name, analysis_result))
            story.append(PageBreak())
            
            # Executive Summary
            story.extend(self._create_executive_summary(analysis_result, file_name))
            story.append(Spacer(1, 0.3*inch))
            
            # File Information
            story.extend(self._create_file_info_section(analysis_result, file_name))
            story.append(Spacer(1, 0.2*inch))
            
            # VirusTotal Results
            if analysis_result.get('virustotal', {}).get('found') is not None and not analysis_result['virustotal'].get('demo_mode'):
                story.extend(self._create_virustotal_section(analysis_result['virustotal']))
                story.append(Spacer(1, 0.2*inch))
            
            # Static Analysis
            story.extend(self._create_static_analysis_section(analysis_result))
            story.append(Spacer(1, 0.2*inch))
            
            # IOCs
            if 'iocs' in analysis_result:
                story.extend(self._create_iocs_section(analysis_result['iocs']))
                story.append(Spacer(1, 0.2*inch))
            
            # Detected Threats
            story.extend(self._create_threats_section(analysis_result))
            story.append(Spacer(1, 0.2*inch))
            
            # Recommendations
            story.extend(self._create_recommendations_section(analysis_result))
            
            # Build PDF
            doc.build(story, onFirstPage=self._add_page_number, onLaterPages=self._add_page_number)
            
            logger.info(f"PDF report generated: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error generating PDF report: {str(e)}")
            raise
    
    def _create_cover_page(self, file_name: str, analysis_result: Dict) -> List:
        """Tạo trang bìa"""
        elements = []
        
        # Logo/Title
        title = Paragraph("🛡️ BANKSECURE<br/>Malware Analysis Report", self.styles['CustomTitle'])
        elements.append(Spacer(1, 2*inch))
        elements.append(title)
        elements.append(Spacer(1, 0.5*inch))
        
        # File name
        file_para = Paragraph(f"<b>Analyzed File:</b><br/>{file_name}", self.styles['Normal'])
        elements.append(file_para)
        elements.append(Spacer(1, 0.3*inch))
        
        # Threat level
        threat_level = analysis_result.get('threat_level', 0)
        severity = self._get_severity_label(threat_level)
        color_hex = self._get_severity_color_hex(threat_level)
        
        threat_para = Paragraph(
            f'<para alignment="center" fontSize="18"><b>Threat Level: <font color="{color_hex}">{threat_level}/100 - {severity}</font></b></para>',
            self.styles['Normal']
        )
        elements.append(threat_para)
        elements.append(Spacer(1, 0.5*inch))
        
        # Date
        date_para = Paragraph(
            f'<para alignment="center">Analysis Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</para>',
            self.styles['Normal']
        )
        elements.append(date_para)
        
        elements.append(Spacer(1, 2*inch))
        
        # Confidential notice
        notice = Paragraph(
            '<para alignment="center" fontSize="10"><i>CONFIDENTIAL - Internal Security Report</i></para>',
            self.styles['Normal']
        )
        elements.append(notice)
        
        return elements
    
    def _create_executive_summary(self, analysis_result: Dict, file_name: str) -> List:
        """Tạo phần Executive Summary"""
        elements = []
        
        elements.append(Paragraph("Executive Summary", self.styles['CustomSubtitle']))
        
        threat_level = analysis_result.get('threat_level', 0)
        is_malicious = analysis_result.get('is_malicious', False)
        
        if is_malicious:
            summary_text = f"""
            The analyzed file "<b>{file_name}</b>" has been classified as <b><font color="red">MALICIOUS</font></b> 
            with a threat level of <b>{threat_level}/100</b>. The static analysis detected multiple suspicious 
            behaviors and patterns consistent with malware activity. Immediate action is recommended to contain 
            and remediate this threat.
            """
        else:
            summary_text = f"""
            The analyzed file "<b>{file_name}</b>" appears to be <b><font color="green">CLEAN</font></b> or 
            shows minimal suspicious activity with a threat level of <b>{threat_level}/100</b>. However, 
            continuous monitoring is recommended as part of defense-in-depth strategy.
            """
        
        elements.append(Paragraph(summary_text, self.styles['BodyText']))
        elements.append(Spacer(1, 0.2*inch))
        
        # Key findings
        details = analysis_result.get('details', {})
        
        findings_data = [
            ['Key Finding', 'Status'],
            ['Malicious', '✓ Yes' if is_malicious else '✗ No'],
            ['Suspicious Patterns', str(details.get('suspicious_patterns', 0))],
            ['Network Indicators', str(details.get('network_connections', 0))],
        ]
        
        findings_table = Table(findings_data, colWidths=[3.5*inch, 2.5*inch])
        findings_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066cc')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        elements.append(findings_table)
        
        return elements
    
    def _create_file_info_section(self, analysis_result: Dict, file_name: str) -> List:
        """Tạo phần thông tin file"""
        elements = []
        
        elements.append(Paragraph("File Information", self.styles['CustomSubtitle']))
        
        details = analysis_result.get('details', {})
        
        file_data = [
            ['Property', 'Value'],
            ['File Name', file_name],
            ['File Size', f"{details.get('file_size', 0):,} bytes"],
            ['File Type', details.get('file_type', 'Unknown')],
            ['File Extension', details.get('file_extension', 'N/A')],
            ['Line Count', str(details.get('line_count', 'N/A'))],
        ]
        
        file_table = Table(file_data, colWidths=[2*inch, 4*inch])
        file_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0066cc')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        elements.append(file_table)
        
        return elements
    
    def _create_virustotal_section(self, vt_data: Dict) -> List:
        """Tạo phần VirusTotal analysis"""
        elements = []
        
        elements.append(Paragraph("VirusTotal Analysis", self.styles['CustomSubtitle']))
        
        if not vt_data.get('found'):
            elements.append(Paragraph("File not found in VirusTotal database.", self.styles['Normal']))
            return elements
        
        # Summary
        stats = vt_data.get('stats', {})
        summary_text = f"""
        The file was analyzed by <b>{vt_data.get('total_engines', 0)}</b> antivirus engines on VirusTotal.
        <b>{stats.get('malicious', 0)}</b> engines flagged it as malicious (Detection rate: <b>{vt_data.get('detection_rate', 0)}%</b>).
        Reputation score: <b>{vt_data.get('reputation', 0)}</b>.
        """
        elements.append(Paragraph(summary_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.15*inch))
        
        # Stats table
        stats_data = [
            ['Category', 'Count'],
            ['Malicious', str(stats.get('malicious', 0))],
            ['Suspicious', str(stats.get('suspicious', 0))],
            ['Undetected', str(stats.get('undetected', 0))],
            ['Harmless', str(stats.get('harmless', 0))],
        ]
        
        stats_table = Table(stats_data, colWidths=[3*inch, 3*inch])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#28a745')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        elements.append(stats_table)
        
        # Top detections
        if vt_data.get('detections'):
            elements.append(Spacer(1, 0.15*inch))
            elements.append(Paragraph("Top Antivirus Detections:", self.styles['SectionHeader']))
            
            detection_data = [['Engine', 'Result']]
            for detection in vt_data['detections'][:10]:
                detection_data.append([
                    detection.get('engine', 'Unknown'),
                    detection.get('result', 'Malicious')
                ])
            
            detection_table = Table(detection_data, colWidths=[2*inch, 4*inch])
            detection_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc3545')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                ('FONTSIZE', (0, 0), (-1, -1), 9),
            ]))
            
            elements.append(detection_table)
        
        return elements
    
    def _create_static_analysis_section(self, analysis_result: Dict) -> List:
        """Tạo phần Static Analysis"""
        elements = []
        
        elements.append(Paragraph("Static Analysis", self.styles['CustomSubtitle']))
        
        details = analysis_result.get('details', {})
        
        static_text = """
        The file content was inspected without being executed. Runtime behavior was not observed.
        """
        elements.append(Paragraph(static_text, self.styles['Normal']))
        elements.append(Spacer(1, 0.1*inch))
        
        static_data = [
            ['Metric', 'Value'],
            ['File Executed', 'No'],
            ['Suspicious Patterns', str(details.get('suspicious_patterns', 0))],
            ['Network Indicators', str(details.get('network_connections', 0))],
        ]
        
        static_table = Table(static_data, colWidths=[3*inch, 3*inch])
        static_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6c757d')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        
        elements.append(static_table)
        
        return elements
    
    def _create_iocs_section(self, iocs: Dict) -> List:
        """Tạo phần Indicators of Compromise"""
        elements = []
        
        elements.append(Paragraph("Indicators of Compromise (IOCs)", self.styles['CustomSubtitle']))
        
        stats = iocs.get('statistics', {})
        
        # IOC Summary
        ioc_summary = f"""
        Total IOCs extracted: <b>{sum(stats.values())}</b><br/>
        - IP Addresses: {stats.get('total_ips', 0)} ({stats.get('suspicious_ips', 0)} suspicious)<br/>
        - Domains: {stats.get('total_domains', 0)} ({stats.get('suspicious_domains', 0)} suspicious)<br/>
        - URLs: {stats.get('total_urls', 0)}<br/>
        - Crypto Wallets: {stats.get('total_crypto_wallets', 0)}<br/>
        - Registry Keys: {stats.get('total_registry_keys', 0)}
        """
        elements.append(Paragraph(ioc_summary, self.styles['Normal']))
        elements.append(Spacer(1, 0.15*inch))
        
        # Suspicious IOCs
        if iocs.get('suspicious_indicators'):
            elements.append(Paragraph("Critical Suspicious Indicators:", self.styles['SectionHeader']))
            
            sus_data = [['Type', 'Value', 'Severity']]
            for indicator in iocs['suspicious_indicators'][:15]:  # Top 15
                sus_data.append([
                    indicator.get('type', 'Unknown'),
                    indicator.get('value', 'N/A')[:50],  # Truncate long values
                    indicator.get('severity', 'Medium')
                ])
            
            sus_table = Table(sus_data, colWidths=[1.5*inch, 3.5*inch, 1*inch])
            sus_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ffc107')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
            ]))
            
            elements.append(sus_table)
        
        return elements
    
    def _create_threats_section(self, analysis_result: Dict) -> List:
        """Tạo phần Detected Threats"""
        elements = []
        
        elements.append(Paragraph("Detected Threats", self.styles['CustomSubtitle']))
        
        details = analysis_result.get('details', {})
        sandbox = details.get('sandbox_analysis', {})
        threats = sandbox.get('detected_threats', [])
        
        if not threats:
            elements.append(Paragraph("No specific threats were identified.", self.styles['Normal']))
            return elements
        
        threat_data = [['#', 'Type', 'Description', 'Severity']]
        for i, threat in enumerate(threats[:20], 1):  # Top 20
            threat_data.append([
                str(i),
                threat.get('type', 'Unknown'),
                threat.get('description', 'N/A')[:60],  # Truncate
                threat.get('severity', 'Medium')
            ])
        
        threat_table = Table(threat_data, colWidths=[0.4*inch, 1.5*inch, 3.1*inch, 1*inch])
        threat_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc3545')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (0, -1), 'CENTER'),
            ('ALIGN', (1, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ('FONTSIZE', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(threat_table)
        
        return elements
    
    def _create_recommendations_section(self, analysis_result: Dict) -> List:
        """Tạo phần Recommendations"""
        elements = []
        
        elements.append(Paragraph("Recommendations", self.styles['CustomSubtitle']))
        
        is_malicious = analysis_result.get('is_malicious', False)
        threat_level = analysis_result.get('threat_level', 0)
        
        if is_malicious or threat_level > 50:
            recommendations = """
            <b>Immediate Actions Required:</b><br/>
            1. <b>Isolate the System:</b> Disconnect the affected system from the network immediately<br/>
            2. <b>Quarantine the File:</b> Move the suspicious file to a secure quarantine location<br/>
            3. <b>Full System Scan:</b> Run comprehensive antivirus scan with updated definitions<br/>
            4. <b>Check for Persistence:</b> Review startup programs, scheduled tasks, and registry keys<br/>
            5. <b>Network Analysis:</b> Investigate network logs for unauthorized connections<br/>
            6. <b>Data Backup:</b> Ensure critical data is backed up before remediation<br/>
            7. <b>Password Reset:</b> Consider resetting passwords for sensitive accounts<br/>
            8. <b>Incident Report:</b> Document the incident for security team review<br/>
            <br/>
            <b>Long-term Measures:</b><br/>
            - Update all security software and operating system patches<br/>
            - Implement application whitelisting<br/>
            - Enhance user security awareness training<br/>
            - Review and update incident response procedures
            """
        else:
            recommendations = """
            <b>Recommended Actions:</b><br/>
            1. Continue monitoring the file and system for any unusual behavior<br/>
            2. Keep antivirus definitions up to date<br/>
            3. Apply latest security patches<br/>
            4. Maintain regular backup schedule<br/>
            5. Follow security best practices<br/>
            <br/>
            <b>Note:</b> While this file appears to be clean, maintain vigilance as part of defense-in-depth strategy.
            """
        
        elements.append(Paragraph(recommendations, self.styles['Normal']))
        
        return elements
    
    def _add_page_number(self, canvas, doc):
        """Thêm số trang vào footer"""
        page_num = canvas.getPageNumber()
        text = f"Page {page_num}"
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.drawRightString(7.5*inch, 0.5*inch, text)
        canvas.drawString(inch, 0.5*inch, "BankSecure Malware Analysis Report")
        canvas.restoreState()
    
    def _get_severity_label(self, threat_level: int) -> str:
        """Chuyển đổi threat level thành label"""
        if threat_level >= 80:
            return "CRITICAL"
        elif threat_level >= 60:
            return "HIGH"
        elif threat_level >= 40:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _get_severity_color_hex(self, threat_level: int) -> str:
        """Lấy màu cho severity level"""
        if threat_level >= 80:
            return "#dc3545"
        elif threat_level >= 60:
            return "#fd7e14"
        elif threat_level >= 40:
            return "#ffc107"
        else:
            return "#28a745"

