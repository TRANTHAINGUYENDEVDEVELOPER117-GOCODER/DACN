import logging
import json
from datetime import date, datetime, timedelta
from typing import Dict, List, Optional
import dbapi

logger = logging.getLogger(__name__)

class AuditLogger:
    """
    Ghi lại tất cả các hành động của người dùng trong hệ thống
    - Login/Logout
    - File analysis
    - Configuration changes
    - User management
    - Report generation
    """
    
    def __init__(self, db_file: str = "banksecure.db"):
        self.db_file = db_file
        self._init_audit_table()
    
    def _init_audit_table(self):
        """Khởi tạo bảng audit logs"""
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                username TEXT,
                action_type TEXT NOT NULL,
                action_description TEXT,
                resource_type TEXT,
                resource_id TEXT,
                ip_address TEXT,
                user_agent TEXT,
                status TEXT,
                details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
            ''')
            
            # Create indexes for better performance
            cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_audit_user_id 
            ON audit_logs (user_id)
            ''')
            
            cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_audit_action_type 
            ON audit_logs (action_type)
            ''')
            
            cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_audit_created_at 
            ON audit_logs (created_at)
            ''')
            
            conn.commit()
            conn.close()
            
            logger.info("Audit log table initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing audit table: {str(e)}")
    
    def log_action(
        self,
        action_type: str,
        action_description: str,
        user_id: Optional[int] = None,
        username: Optional[str] = None,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        status: str = "SUCCESS",
        details: Optional[Dict] = None
    ) -> bool:
        """
        Ghi log một hành động
        
        Args:
            action_type: Loại hành động (LOGIN, LOGOUT, FILE_ANALYSIS, etc.)
            action_description: Mô tả chi tiết hành động
            user_id: ID người dùng
            username: Tên người dùng
            resource_type: Loại tài nguyên (FILE, USER, REPORT, etc.)
            resource_id: ID của tài nguyên
            ip_address: Địa chỉ IP
            user_agent: User agent string
            status: Trạng thái (SUCCESS, FAILED, ERROR)
            details: Chi tiết bổ sung (JSON)
            
        Returns:
            True nếu ghi log thành công
        """
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            details_json = json.dumps(details) if details else None
            
            cursor.execute('''
            INSERT INTO audit_logs (
                user_id, username, action_type, action_description,
                resource_type, resource_id, ip_address, user_agent,
                status, details
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id, username, action_type, action_description,
                resource_type, resource_id, ip_address, user_agent,
                status, details_json
            ))
            
            conn.commit()
            conn.close()
            
            return True
            
        except Exception as e:
            logger.error(f"Error logging action: {str(e)}")
            return False
    
    def log_login(
        self,
        user_id: int,
        username: str,
        ip_address: str,
        user_agent: str,
        success: bool = True
    ) -> bool:
        """Log đăng nhập"""
        return self.log_action(
            action_type="LOGIN",
            action_description=f"User '{username}' logged in" if success else f"Failed login attempt for '{username}'",
            user_id=user_id if success else None,
            username=username,
            ip_address=ip_address,
            user_agent=user_agent,
            status="SUCCESS" if success else "FAILED"
        )
    
    def log_logout(
        self,
        user_id: int,
        username: str,
        ip_address: str
    ) -> bool:
        """Log đăng xuất"""
        return self.log_action(
            action_type="LOGOUT",
            action_description=f"User '{username}' logged out",
            user_id=user_id,
            username=username,
            ip_address=ip_address,
            status="SUCCESS"
        )
    
    def log_file_analysis(
        self,
        user_id: int,
        username: str,
        file_name: str,
        file_size: int,
        threat_level: int,
        is_malicious: bool,
        ip_address: str,
        analysis_id: Optional[int] = None
    ) -> bool:
        """Log phân tích file"""
        return self.log_action(
            action_type="FILE_ANALYSIS",
            action_description=f"User '{username}' analyzed file '{file_name}'",
            user_id=user_id,
            username=username,
            resource_type="FILE",
            resource_id=str(analysis_id) if analysis_id else None,
            ip_address=ip_address,
            status="SUCCESS",
            details={
                'file_name': file_name,
                'file_size': file_size,
                'threat_level': threat_level,
                'is_malicious': is_malicious
            }
        )
    
    def log_report_generation(
        self,
        user_id: int,
        username: str,
        report_type: str,
        report_id: str,
        ip_address: str
    ) -> bool:
        """Log tạo báo cáo"""
        return self.log_action(
            action_type="REPORT_GENERATION",
            action_description=f"User '{username}' generated {report_type} report",
            user_id=user_id,
            username=username,
            resource_type="REPORT",
            resource_id=report_id,
            ip_address=ip_address,
            status="SUCCESS"
        )
    
    def log_user_management(
        self,
        admin_id: int,
        admin_username: str,
        action: str,
        target_username: str,
        ip_address: str,
        success: bool = True
    ) -> bool:
        """Log quản lý người dùng"""
        return self.log_action(
            action_type="USER_MANAGEMENT",
            action_description=f"Admin '{admin_username}' {action} user '{target_username}'",
            user_id=admin_id,
            username=admin_username,
            resource_type="USER",
            resource_id=target_username,
            ip_address=ip_address,
            status="SUCCESS" if success else "FAILED"
        )
    
    def log_config_change(
        self,
        user_id: int,
        username: str,
        config_key: str,
        old_value: str,
        new_value: str,
        ip_address: str
    ) -> bool:
        """Log thay đổi cấu hình"""
        return self.log_action(
            action_type="CONFIG_CHANGE",
            action_description=f"User '{username}' changed configuration '{config_key}'",
            user_id=user_id,
            username=username,
            resource_type="CONFIG",
            resource_id=config_key,
            ip_address=ip_address,
            status="SUCCESS",
            details={
                'config_key': config_key,
                'old_value': old_value,
                'new_value': new_value
            }
        )
    
    def log_security_event(
        self,
        event_type: str,
        description: str,
        severity: str,
        user_id: Optional[int] = None,
        username: Optional[str] = None,
        ip_address: Optional[str] = None,
        details: Optional[Dict] = None
    ) -> bool:
        """Log sự kiện bảo mật"""
        return self.log_action(
            action_type="SECURITY_EVENT",
            action_description=description,
            user_id=user_id,
            username=username,
            ip_address=ip_address,
            status=severity,
            details=details
        )
    
    def get_logs(
        self,
        user_id: Optional[int] = None,
        action_type: Optional[str] = None,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 100,
        offset: int = 0
    ) -> List[Dict]:
        """
        Lấy audit logs với filters
        
        Args:
            user_id: Filter theo user ID
            action_type: Filter theo loại hành động
            start_date: Ngày bắt đầu (YYYY-MM-DD)
            end_date: Ngày kết thúc (YYYY-MM-DD)
            limit: Số lượng records
            offset: Offset cho pagination
            
        Returns:
            Danh sách audit logs
        """
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            query = "SELECT * FROM audit_logs WHERE 1=1"
            params = []
            
            if user_id:
                query += " AND user_id = ?"
                params.append(user_id)
            
            if action_type:
                query += " AND action_type = ?"
                params.append(action_type)
            
            if start_date:
                query += " AND created_at >= ?"
                params.append(date.fromisoformat(start_date).isoformat())
            
            if end_date:
                query += " AND created_at < ?"
                params.append((date.fromisoformat(end_date) + timedelta(days=1)).isoformat())
            
            query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
            params.extend([limit, offset])
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            
            logs = []
            for row in rows:
                log = dict(row)
                # Parse JSON details
                if log.get('details'):
                    try:
                        log['details'] = json.loads(log['details'])
                    except:
                        pass
                logs.append(log)
            
            conn.close()
            return logs
            
        except Exception as e:
            logger.error(f"Error getting audit logs: {str(e)}")
            return []
    
    def get_statistics(
        self,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> Dict:
        """
        Lấy thống kê audit logs
        
        Returns:
            Dict chứa các thống kê
        """
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            date_filter = ""
            params = []
            
            if start_date:
                date_filter += " AND created_at >= ?"
                params.append(date.fromisoformat(start_date).isoformat())
            
            if end_date:
                date_filter += " AND created_at < ?"
                params.append((date.fromisoformat(end_date) + timedelta(days=1)).isoformat())
            
            # Total actions
            cursor.execute(f"SELECT COUNT(*) FROM audit_logs WHERE 1=1{date_filter}", params)
            total_actions = cursor.fetchone()[0]
            
            # Actions by type
            cursor.execute(f'''
            SELECT action_type, COUNT(*) as count 
            FROM audit_logs 
            WHERE 1=1{date_filter}
            GROUP BY action_type
            ORDER BY count DESC
            ''', params)
            actions_by_type = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Top users
            cursor.execute(f'''
            SELECT username, COUNT(*) as count 
            FROM audit_logs 
            WHERE username IS NOT NULL{date_filter}
            GROUP BY username
            ORDER BY count DESC
            LIMIT 10
            ''', params)
            top_users = {row[0]: row[1] for row in cursor.fetchall()}
            
            # Failed actions
            cursor.execute(f'''
            SELECT COUNT(*) FROM audit_logs 
            WHERE status = 'FAILED'{date_filter}
            ''', params)
            failed_actions = cursor.fetchone()[0]
            
            # Security events
            cursor.execute(f'''
            SELECT COUNT(*) FROM audit_logs 
            WHERE action_type = 'SECURITY_EVENT'{date_filter}
            ''', params)
            security_events = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_actions': total_actions,
                'actions_by_type': actions_by_type,
                'top_users': top_users,
                'failed_actions': failed_actions,
                'security_events': security_events
            }
            
        except Exception as e:
            logger.error(f"Error getting audit statistics: {str(e)}")
            return {}
    
    def get_user_activity(
        self,
        user_id: int,
        days: int = 30
    ) -> List[Dict]:
        """Lấy hoạt động của user trong N ngày gần đây"""
        start_date = (datetime.now().date() - timedelta(days=days)).isoformat()
        return self.get_logs(user_id=user_id, start_date=start_date, limit=1000)
    
    def cleanup_old_logs(self, days_to_keep: int = 365) -> int:
        """
        Xóa logs cũ hơn N ngày
        
        Args:
            days_to_keep: Số ngày giữ lại logs
            
        Returns:
            Số lượng logs đã xóa
        """
        try:
            conn = dbapi.connect(self.db_file)
            cursor = conn.cursor()
            
            cutoff_date = (datetime.now().date() - timedelta(days=days_to_keep)).isoformat()
            
            cursor.execute('''
            DELETE FROM audit_logs 
            WHERE created_at < ?
            ''', (cutoff_date,))
            
            deleted_count = cursor.rowcount
            conn.commit()
            conn.close()
            
            logger.info(f"Cleaned up {deleted_count} old audit logs")
            return deleted_count
            
        except Exception as e:
            logger.error(f"Error cleaning up audit logs: {str(e)}")
            return 0

