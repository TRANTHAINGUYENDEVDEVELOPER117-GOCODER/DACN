import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from typing import Dict, List, Optional
from datetime import datetime
import os

from config import read_secret

logger = logging.getLogger(__name__)

class EmailAlerter:
    """
    Gửi email cảnh báo khi phát hiện mã độc nguy hiểm
    Hỗ trợ Gmail, Outlook và SMTP servers khác
    """
    
    def __init__(
        self,
        smtp_server: str = "smtp.gmail.com",
        smtp_port: int = 587,
        sender_email: str = "",
        sender_password: str = "",
        use_tls: bool = True
    ):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email or "banksecure@example.com"
        self.sender_password = sender_password or "your_app_password"
        self.use_tls = use_tls
        self.demo_mode = not sender_password or sender_password == "your_app_password"
    
    @classmethod
    def from_environment(cls):
        """Chưa có SMTP_PASSWORD thì ở chế độ demo_mode, không gửi gì."""
        return cls(os.environ.get('SMTP_HOST') or 'smtp.gmail.com', int(os.environ.get('SMTP_PORT') or 587),
                   os.environ.get('SMTP_USER', ''), read_secret('SMTP_PASSWORD'))
    
    def send_threat_alert(
        self,
        recipient_emails: List[str],
        analysis_result: Dict,
        file_name: str,
        threat_level: int
    ) -> bool:
        """
        Gửi cảnh báo về mối đe dọa được phát hiện
        
        Args:
            recipient_emails: Danh sách email người nhận
            analysis_result: Kết quả phân tích
            file_name: Tên file được phân tích
            threat_level: Mức độ đe dọa (0-100)
            
        Returns:
            True nếu gửi thành công, False nếu thất bại
        """
        try:
            # Tạo subject dựa trên mức độ đe dọa
            severity = self._get_severity_label(threat_level)
            subject = f"🚨 [{severity}] Malware Detected: {file_name}"
            
            # Tạo nội dung email
            html_content = self._create_threat_email_html(
                analysis_result, file_name, threat_level
            )
            
            # Gửi email
            return self._send_email(
                recipient_emails,
                subject,
                html_content,
                is_html=True
            )
            
        except Exception as e:
            logger.error(f"Error sending threat alert: {str(e)}")
            return False
    
    def send_report_email(
        self,
        recipient_email: str,
        analysis_result: Dict,
        file_name: str,
        pdf_path: Optional[str] = None
    ) -> bool:
        """
        Gửi báo cáo phân tích mã độc qua email (kèm PDF nếu có)
        
        Args:
            recipient_email: Email người nhận
            analysis_result: Kết quả phân tích
            file_name: Tên file được phân tích
            pdf_path: Đường dẫn đến file PDF báo cáo (optional)
            
        Returns:
            True nếu gửi thành công
        """
        try:
            threat_level = analysis_result.get('threat_level', 0)
            is_malicious = analysis_result.get('is_malicious', False)
            
            # Tạo subject
            status = "⚠️ MALICIOUS" if is_malicious else "✅ SAFE"
            subject = f"[BankSecure] {status} - Analysis Report: {file_name}"
            
            # Tạo nội dung email
            html_content = self._create_report_email_html(
                analysis_result, file_name, threat_level
            )
            
            # Gửi email với PDF attachment
            attachments = [pdf_path] if pdf_path and os.path.exists(pdf_path) else None
            return self._send_email(
                [recipient_email],
                subject,
                html_content,
                is_html=True,
                attachments=attachments
            )
            
        except Exception as e:
            logger.error(f"Error sending report email: {str(e)}")
            return False
    
    def send_summary_report(
        self,
        recipient_emails: List[str],
        summary_data: Dict,
        period: str = "daily"
    ) -> bool:
        """
        Gửi báo cáo tổng hợp theo định kỳ
        
        Args:
            recipient_emails: Danh sách email người nhận
            summary_data: Dữ liệu tổng hợp
            period: Chu kỳ báo cáo (daily, weekly, monthly)
            
        Returns:
            True nếu gửi thành công
        """
        try:
            subject = f"📊 BankSecure {period.title()} Security Report - {datetime.now().strftime('%Y-%m-%d')}"
            
            html_content = self._create_summary_email_html(summary_data, period)
            
            return self._send_email(
                recipient_emails,
                subject,
                html_content,
                is_html=True
            )
            
        except Exception as e:
            logger.error(f"Error sending summary report: {str(e)}")
            return False
    
    def _send_email(
        self,
        recipient_emails: List[str],
        subject: str,
        content: str,
        is_html: bool = False,
        attachments: Optional[List[str]] = None
    ) -> bool:
        """
        Gửi email thực tế
        """
        if self.demo_mode:
            logger.info(f"[DEMO MODE] Would send email to {recipient_emails}")
            logger.info(f"[DEMO MODE] Subject: {subject}")
            logger.info(f"[DEMO MODE] Email content prepared successfully")
            return True
        
        try:
            # Tạo message
            message = MIMEMultipart()
            message['From'] = self.sender_email
            message['To'] = ', '.join(recipient_emails)
            message['Subject'] = subject
            message['Date'] = datetime.now().strftime('%a, %d %b %Y %H:%M:%S %z')
            
            # Attach nội dung
            if is_html:
                message.attach(MIMEText(content, 'html'))
            else:
                message.attach(MIMEText(content, 'plain'))
            
            # Attach files nếu có
            if attachments:
                for file_path in attachments:
                    if os.path.exists(file_path):
                        self._attach_file(message, file_path)
            
            # Kết nối và gửi
            with smtplib.SMTP(self.smtp_server, self.smtp_port, timeout=20) as server:
                if self.use_tls:
                    server.starttls()
                
                server.login(self.sender_email, self.sender_password)
                server.send_message(message)
            
            logger.info(f"Email sent successfully to {recipient_emails}")
            return True
            
        except smtplib.SMTPAuthenticationError:
            logger.error("SMTP Authentication failed. Check credentials.")
            return False
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error: {str(e)}")
            return False
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return False
    
    def _attach_file(self, message: MIMEMultipart, file_path: str):
        """Đính kèm file vào email"""
        try:
            with open(file_path, 'rb') as f:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(f.read())
            
            encoders.encode_base64(part)
            part.add_header(
                'Content-Disposition',
                f'attachment; filename={os.path.basename(file_path)}'
            )
            message.attach(part)
            
        except Exception as e:
            logger.error(f"Error attaching file {file_path}: {str(e)}")
    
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
    
    def _get_severity_color(self, threat_level: int) -> str:
        """Lấy màu cho severity level"""
        if threat_level >= 80:
            return "#dc3545"  # Red
        elif threat_level >= 60:
            return "#fd7e14"  # Orange
        elif threat_level >= 40:
            return "#ffc107"  # Yellow
        else:
            return "#28a745"  # Green
    
    def _create_threat_email_html(
        self,
        analysis_result: Dict,
        file_name: str,
        threat_level: int
    ) -> str:
        """Tạo HTML content cho email cảnh báo"""
        severity = self._get_severity_label(threat_level)
        color = self._get_severity_color(threat_level)
        
        details = analysis_result.get('details', {})
        sandbox = details.get('sandbox_analysis', {})
        threats = sandbox.get('detected_threats', [])
        
        # Lấy thông tin VirusTotal nếu có
        vt_info = analysis_result.get('virustotal', {})
        vt_html = ""
        if vt_info.get('found'):
            vt_html = f"""
            <div style="background-color: #f8f9fa; padding: 15px; margin: 15px 0; border-radius: 5px;">
                <h3 style="color: #495057; margin-top: 0;">VirusTotal Analysis</h3>
                <p><strong>Detection Rate:</strong> {vt_info.get('detection_rate', 0)}% 
                   ({vt_info.get('stats', {}).get('malicious', 0)}/{vt_info.get('total_engines', 0)} engines)</p>
                <p><strong>Reputation Score:</strong> {vt_info.get('reputation', 0)}</p>
            </div>
            """
        
        # Lấy thông tin IOCs
        iocs = analysis_result.get('iocs', {})
        ioc_html = ""
        if iocs:
            stats = iocs.get('statistics', {})
            ioc_items = []
            
            if stats.get('suspicious_ips', 0) > 0:
                ioc_items.append(f"<li>🌐 {stats['suspicious_ips']} suspicious IP addresses</li>")
            if stats.get('suspicious_domains', 0) > 0:
                ioc_items.append(f"<li>🌍 {stats['suspicious_domains']} suspicious domains</li>")
            if stats.get('total_crypto_wallets', 0) > 0:
                ioc_items.append(f"<li>💰 {stats['total_crypto_wallets']} cryptocurrency wallets (RANSOMWARE INDICATOR)</li>")
            if stats.get('total_registry_keys', 0) > 0:
                ioc_items.append(f"<li>🔑 {stats['total_registry_keys']} registry persistence keys</li>")
            
            if ioc_items:
                ioc_html = f"""
                <div style="background-color: #fff3cd; padding: 15px; margin: 15px 0; border-radius: 5px; border-left: 4px solid #ffc107;">
                    <h3 style="color: #856404; margin-top: 0;">⚠️ Indicators of Compromise (IOCs)</h3>
                    <ul style="margin-bottom: 0;">
                        {''.join(ioc_items)}
                    </ul>
                </div>
                """
        
        # Top threats
        threat_list = ""
        for i, threat in enumerate(threats[:5], 1):
            threat_list += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{i}</td>
                <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{threat.get('type', 'Unknown')}</td>
                <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">{threat.get('description', 'N/A')}</td>
                <td style="padding: 8px; border-bottom: 1px solid #dee2e6;">
                    <span style="background-color: {self._get_severity_color(80 if threat.get('severity') == 'High' else 50)}; 
                                 color: white; padding: 3px 8px; border-radius: 3px; font-size: 12px;">
                        {threat.get('severity', 'Medium')}
                    </span>
                </td>
            </tr>
            """
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: {color}; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #ffffff; padding: 20px; border: 1px solid #dee2e6; }}
                .footer {{ background-color: #f8f9fa; padding: 15px; text-align: center; border-radius: 0 0 5px 5px; font-size: 12px; color: #6c757d; }}
                .alert-box {{ background-color: #f8d7da; border: 1px solid #f5c6cb; color: #721c24; padding: 15px; margin: 15px 0; border-radius: 5px; }}
                table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
                th {{ background-color: #f8f9fa; padding: 10px; text-align: left; border-bottom: 2px solid #dee2e6; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1 style="margin: 0;">🚨 MALWARE ALERT</h1>
                    <p style="margin: 10px 0 0 0; font-size: 18px;">[{severity}] Threat Detected</p>
                </div>
                
                <div class="content">
                    <div class="alert-box">
                        <h2 style="margin-top: 0;">⚠️ Critical Security Alert</h2>
                        <p>A potentially malicious file has been detected and analyzed by BankSecure Sandbox.</p>
                    </div>
                    
                    <h3>📁 File Information</h3>
                    <table>
                        <tr>
                            <td style="padding: 8px; background-color: #f8f9fa;"><strong>File Name:</strong></td>
                            <td style="padding: 8px;">{file_name}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; background-color: #f8f9fa;"><strong>Threat Level:</strong></td>
                            <td style="padding: 8px;">
                                <span style="background-color: {color}; color: white; padding: 5px 10px; border-radius: 3px; font-weight: bold;">
                                    {threat_level}/100 - {severity}
                                </span>
                            </td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; background-color: #f8f9fa;"><strong>Detection Time:</strong></td>
                            <td style="padding: 8px;">{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; background-color: #f8f9fa;"><strong>File Size:</strong></td>
                            <td style="padding: 8px;">{details.get('file_size', 0):,} bytes</td>
                        </tr>
                        <tr>
                            <td style="padding: 8px; background-color: #f8f9fa;"><strong>File Type:</strong></td>
                            <td style="padding: 8px;">{details.get('file_type', 'Unknown')}</td>
                        </tr>
                    </table>
                    
                    {vt_html}
                    
                    {ioc_html}
                    
                    <h3>🔍 Detected Threats (Top 5)</h3>
                    <table>
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>Type</th>
                                <th>Description</th>
                                <th>Severity</th>
                            </tr>
                        </thead>
                        <tbody>
                            {threat_list if threat_list else '<tr><td colspan="4" style="padding: 15px; text-align: center;">No specific threats listed</td></tr>'}
                        </tbody>
                    </table>
                    
                    <h3>📊 Static Analysis Summary (file was not executed)</h3>
                    <ul>
                        <li><strong>Suspicious Patterns:</strong> {details.get('suspicious_patterns', 0)}</li>
                        <li><strong>Network Indicators:</strong> {details.get('network_connections', 0)}</li>
                    </ul>
                    
                    <div style="background-color: #d1ecf1; border: 1px solid #bee5eb; color: #0c5460; padding: 15px; margin: 20px 0; border-radius: 5px;">
                        <h3 style="margin-top: 0;">🛡️ Recommended Actions</h3>
                        <ol style="margin-bottom: 0;">
                            <li>Isolate the affected system immediately</li>
                            <li>Quarantine or delete the suspicious file</li>
                            <li>Run a full system scan with updated antivirus</li>
                            <li>Check for similar files in the network</li>
                            <li>Review system logs for unauthorized access</li>
                            <li>Update all security patches and definitions</li>
                        </ol>
                    </div>
                </div>
                
                <div class="footer">
                    <p><strong>BankSecure Malware Detection System</strong></p>
                    <p>This is an automated alert. For more information, please log in to the BankSecure dashboard.</p>
                    <p style="margin-top: 10px;">© 2024 BankSecure. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _create_report_email_html(
        self,
        analysis_result: Dict,
        file_name: str,
        threat_level: int
    ) -> str:
        """Tạo HTML content cho email báo cáo phân tích"""
        is_malicious = analysis_result.get('is_malicious', False)
        color = '#dc3545' if is_malicious else '#28a745'
        status = 'MALICIOUS' if is_malicious else 'SAFE'
        
        details = analysis_result.get('details', {})
        sandbox = details.get('sandbox_analysis', {})
        
        # Summary
        summary_html = f"""
        <div style="background-color: {'#f8d7da' if is_malicious else '#d4edda'}; 
                    padding: 20px; margin: 15px 0; border-radius: 5px; 
                    border-left: 4px solid {color};">
            <h2 style="margin-top: 0; color: {color};">
                {'⚠️ MALICIOUS FILE DETECTED!' if is_malicious else '✅ FILE APPEARS SAFE'}
            </h2>
            <p style="font-size: 16px; margin-bottom: 0;">
                Threat Level: <strong>{threat_level}%</strong>
            </p>
        </div>
        """
        
        # VirusTotal section
        vt_info = analysis_result.get('virustotal', {})
        vt_html = ""
        if vt_info.get('found'):
            vt_html = f"""
            <div style="background-color: #f8f9fa; padding: 15px; margin: 15px 0; border-radius: 5px;">
                <h3 style="color: #495057; margin-top: 0;">🦠 VirusTotal Analysis</h3>
                <p><strong>Detection Rate:</strong> {vt_info.get('detection_rate', 0)}% 
                   ({vt_info.get('stats', {}).get('malicious', 0)}/{vt_info.get('total_engines', 0)} engines)</p>
                {f"<p><strong>First Seen:</strong> {vt_info.get('first_submission_date', 'N/A')}</p>" if vt_info.get('first_submission_date') else ""}
            </div>
            """
        
        # IOCs section
        iocs = analysis_result.get('iocs', {})
        ioc_html = ""
        if iocs and iocs.get('statistics'):
            stats = iocs.get('statistics', {})
            ioc_items = []
            
            if stats.get('total_ips', 0) > 0:
                ioc_items.append(f"<li>📍 {stats['total_ips']} IP addresses found</li>")
            if stats.get('total_domains', 0) > 0:
                ioc_items.append(f"<li>🌐 {stats['total_domains']} domains found</li>")
            if stats.get('total_crypto_wallets', 0) > 0:
                ioc_items.append(f"<li>💰 {stats['total_crypto_wallets']} crypto wallets (CRITICAL)</li>")
            
            if ioc_items:
                ioc_html = f"""
                <div style="background-color: #fff3cd; padding: 15px; margin: 15px 0; border-radius: 5px;">
                    <h3 style="color: #856404; margin-top: 0;">🔍 Indicators of Compromise</h3>
                    <ul>{''.join(ioc_items)}</ul>
                </div>
                """
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #667eea; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #ffffff; padding: 20px; border: 1px solid #dee2e6; }}
                .footer {{ background-color: #f8f9fa; padding: 15px; text-align: center; border-radius: 0 0 5px 5px; font-size: 12px; color: #6c757d; }}
                table {{ width: 100%; border-collapse: collapse; margin: 15px 0; }}
                th {{ background-color: #f8f9fa; padding: 10px; text-align: left; border-bottom: 2px solid #dee2e6; }}
                td {{ padding: 8px; border-bottom: 1px solid #dee2e6; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1 style="margin: 0;">🛡️ BankSecure Analysis Report</h1>
                    <p style="margin: 10px 0 0 0;">Malware Analysis Complete</p>
                </div>
                
                <div class="content">
                    {summary_html}
                    
                    <h3>📁 File Information</h3>
                    <table>
                        <tr>
                            <td><strong>File Name:</strong></td>
                            <td>{file_name}</td>
                        </tr>
                        <tr>
                            <td><strong>Analyzed:</strong></td>
                            <td>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</td>
                        </tr>
                        <tr>
                            <td><strong>Threat Level:</strong></td>
                            <td><span style="color: {color}; font-weight: bold;">{threat_level}%</span></td>
                        </tr>
                        <tr>
                            <td><strong>Status:</strong></td>
                            <td><span style="color: {color}; font-weight: bold;">{status}</span></td>
                        </tr>
                    </table>
                    
                    {vt_html}
                    {ioc_html}
                    
                    <div style="background-color: #e7f3ff; padding: 15px; margin: 15px 0; border-radius: 5px;">
                        <h3 style="color: #004085; margin-top: 0;">📄 Detailed PDF Report Attached</h3>
                        <p>A comprehensive PDF report has been attached to this email with complete analysis details.</p>
                    </div>
                    
                    <div style="margin-top: 20px;">
                        <h3>💡 Recommendations</h3>
                        <ul>
                            <li>{"❌ Do NOT execute this file - it has been identified as malicious" if is_malicious else "✅ File appears safe, but always exercise caution"}</li>
                            <li>{"🔒 The file has been automatically quarantined for your safety" if threat_level >= 70 else "📊 Review the detailed PDF report for more information"}</li>
                            <li>🔍 Check the Indicators of Compromise section for network artifacts</li>
                            <li>📧 Forward this report to your security team if needed</li>
                        </ul>
                    </div>
                </div>
                
                <div class="footer">
                    <p>This is an automated message from BankSecure Malware Analysis Platform</p>
                    <p style="margin: 5px 0;">© 2025 BankSecure. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html
    
    def _create_summary_email_html(self, summary_data: Dict, period: str) -> str:
        """Tạo HTML content cho email báo cáo tổng hợp"""
        
        total_scans = summary_data.get('total_scans', 0)
        malicious_found = summary_data.get('malicious_found', 0)
        clean_files = summary_data.get('clean_files', 0)
        critical_threats = summary_data.get('critical_threats', 0)
        
        detection_rate = (malicious_found / total_scans * 100) if total_scans > 0 else 0
        
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
                .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #007bff; color: white; padding: 20px; text-align: center; border-radius: 5px 5px 0 0; }}
                .content {{ background-color: #ffffff; padding: 20px; border: 1px solid #dee2e6; }}
                .stat-box {{ background-color: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 5px; border-left: 4px solid #007bff; }}
                .footer {{ background-color: #f8f9fa; padding: 15px; text-align: center; border-radius: 0 0 5px 5px; font-size: 12px; color: #6c757d; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1 style="margin: 0;">📊 Security Report</h1>
                    <p style="margin: 10px 0 0 0;">{period.title()} Summary - {datetime.now().strftime('%Y-%m-%d')}</p>
                </div>
                
                <div class="content">
                    <h2>Summary Statistics</h2>
                    
                    <div class="stat-box">
                        <h3 style="margin: 0 0 10px 0;">📁 Total Scans</h3>
                        <p style="font-size: 24px; font-weight: bold; margin: 0;">{total_scans}</p>
                    </div>
                    
                    <div class="stat-box">
                        <h3 style="margin: 0 0 10px 0;">🦠 Malicious Files Detected</h3>
                        <p style="font-size: 24px; font-weight: bold; margin: 0; color: #dc3545;">{malicious_found}</p>
                        <p style="margin: 5px 0 0 0; font-size: 14px;">Detection Rate: {detection_rate:.1f}%</p>
                    </div>
                    
                    <div class="stat-box">
                        <h3 style="margin: 0 0 10px 0;">✅ Clean Files</h3>
                        <p style="font-size: 24px; font-weight: bold; margin: 0; color: #28a745;">{clean_files}</p>
                    </div>
                    
                    <div class="stat-box">
                        <h3 style="margin: 0 0 10px 0;">🚨 Critical Threats</h3>
                        <p style="font-size: 24px; font-weight: bold; margin: 0; color: #dc3545;">{critical_threats}</p>
                    </div>
                    
                    <p style="margin-top: 20px; padding: 15px; background-color: #d1ecf1; border-radius: 5px;">
                        <strong>📌 Note:</strong> For detailed analysis and full reports, please visit the BankSecure dashboard.
                    </p>
                </div>
                
                <div class="footer">
                    <p><strong>BankSecure Malware Detection System</strong></p>
                    <p>© 2024 BankSecure. All rights reserved.</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html


# Cấu hình mặc định
DEFAULT_ALERT_CONFIG = {
    'smtp_server': 'smtp.gmail.com',
    'smtp_port': 587,
    'sender_email': 'banksecure@example.com',
    'sender_password': 'your_app_password',
    'admin_emails': ['admin@example.com'],
    'alert_threshold': 70,  # Chỉ gửi cảnh báo khi threat level >= 70
    'send_summary': True,
    'summary_schedule': 'daily'  # daily, weekly, monthly
}

