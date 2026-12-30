"""
BankSecure - Configuration Template
Copy this file to config.py and update with your values
"""

# ===== Flask Configuration =====
FLASK_CONFIG = {
    'SECRET_KEY': 'your-secret-key-change-this-in-production',
    'HOST': 'localhost',
    'PORT': 8000,
    'DEBUG': True  # Set to False in production
}

# ===== Database Configuration =====
DATABASE_CONFIG = {
    'DB_FILE': 'banksecure.db',
    'BACKUP_ENABLED': True,
    'BACKUP_INTERVAL_HOURS': 24
}

# ===== VirusTotal Configuration =====
VIRUSTOTAL_CONFIG = {
    'API_KEY': 'YOUR_VIRUSTOTAL_API_KEY_HERE',  # Get from https://www.virustotal.com/gui/my-apikey
    'ENABLED': True,
    'RATE_LIMIT_SECONDS': 15,  # Free tier: 4 requests/minute
    'TIMEOUT_SECONDS': 30
}

# Instructions to get VirusTotal API Key:
# 1. Register at https://www.virustotal.com/
# 2. Go to your profile -> API Key
# 3. Copy the key and paste above
# 4. Free tier: 4 requests/minute, 500 requests/day

# ===== Email Alerter Configuration =====
EMAIL_CONFIG = {
    'ENABLED': True,
    'SMTP_SERVER': 'smtp.gmail.com',
    'SMTP_PORT': 587,
    'USE_TLS': True,
    'SENDER_EMAIL': 'your-email@gmail.com',
    'SENDER_PASSWORD': 'your-app-password',  # Use App Password for Gmail
    'ADMIN_EMAILS': [
        'admin@company.com',
        'security@company.com'
    ],
    'ALERT_THRESHOLD': 70,  # Send alert if threat level >= 70
    'SEND_SUMMARY': True,
    'SUMMARY_SCHEDULE': 'daily'  # daily, weekly, monthly
}

# Instructions for Gmail App Password:
# 1. Go to https://myaccount.google.com/security
# 2. Enable 2-Step Verification
# 3. Go to App Passwords
# 4. Generate password for "Mail" app
# 5. Copy the 16-character password and paste above

# ===== PDF Report Configuration =====
PDF_CONFIG = {
    'ENABLED': True,
    'OUTPUT_DIR': 'reports',
    'AUTO_GENERATE': True,  # Auto generate PDF for each analysis
    'CLEANUP_DAYS': 30,  # Delete reports older than 30 days
    'MAX_REPORTS': 1000  # Maximum number of reports to keep
}

# ===== Audit Log Configuration =====
AUDIT_CONFIG = {
    'ENABLED': True,
    'LOG_TO_FILE': True,
    'LOG_FILE': 'audit.log',
    'LOG_TO_DATABASE': True,
    'RETENTION_DAYS': 365,  # Keep logs for 1 year
    'AUTO_CLEANUP': True
}

# ===== Sandbox Configuration =====
SANDBOX_CONFIG = {
    'TEMP_DIR': 'temp',
    'MAX_FILE_SIZE_MB': 10,
    'EXECUTION_TIMEOUT': 5,  # seconds
    'ENABLE_DYNAMIC_ANALYSIS': False,  # Set to True for executable analysis
    'NETWORK_MONITORING': True,
    'REGISTRY_MONITORING': True
}

# ===== IOC Extraction Configuration =====
IOC_CONFIG = {
    'ENABLED': True,
    'EXTRACT_IPS': True,
    'EXTRACT_DOMAINS': True,
    'EXTRACT_URLS': True,
    'EXTRACT_EMAILS': True,
    'EXTRACT_HASHES': True,
    'EXTRACT_CRYPTO_WALLETS': True,
    'EXTRACT_REGISTRY_KEYS': True,
    'EXTRACT_CVE_IDS': True
}

# ===== Threat Intelligence =====
THREAT_INTEL_CONFIG = {
    'KNOWN_MALICIOUS_IPS': [
        '185.153.',  # Known malicious IP range
        '91.219.',
        '185.220.',
        '46.166.'
    ],
    'SUSPICIOUS_TLDS': [
        '.tk', '.ml', '.ga', '.cf', '.gq', 
        '.xyz', '.top', '.work', '.click'
    ],
    'SUSPICIOUS_DOMAINS': [
        'banking-secure.tk',
        'data-exfil.xyz',
        'c2-server',
        'malware-cdn'
    ]
}

# ===== Security Settings =====
SECURITY_CONFIG = {
    'MAX_LOGIN_ATTEMPTS': 5,
    'LOGIN_TIMEOUT_MINUTES': 15,
    'SESSION_TIMEOUT_MINUTES': 60,
    'REQUIRE_STRONG_PASSWORD': True,
    'MIN_PASSWORD_LENGTH': 8,
    'PASSWORD_REQUIRE_NUMBERS': True,
    'PASSWORD_REQUIRE_SPECIAL': True
}

# ===== Performance Settings =====
PERFORMANCE_CONFIG = {
    'CACHE_ENABLED': False,  # Enable Redis caching (requires Redis)
    'CACHE_TYPE': 'redis',
    'CACHE_REDIS_URL': 'redis://localhost:6379/0',
    'QUEUE_ENABLED': False,  # Enable Celery queue (requires Celery + Redis)
    'CELERY_BROKER_URL': 'redis://localhost:6379/0',
    'MAX_CONCURRENT_ANALYSIS': 3
}

# ===== Advanced Features (Optional) =====
ADVANCED_CONFIG = {
    # Machine Learning
    'ML_ENABLED': False,
    'ML_MODEL_PATH': 'models/malware_classifier.pkl',
    'ML_CONFIDENCE_THRESHOLD': 0.7,
    
    # YARA Rules
    'YARA_ENABLED': False,
    'YARA_RULES_PATH': 'yara_rules/',
    
    # Docker Sandbox
    'DOCKER_ENABLED': False,
    'DOCKER_IMAGE': 'malware-sandbox:latest',
    'DOCKER_NETWORK_ISOLATION': True,
    
    # Network Analysis
    'NETWORK_ANALYSIS_ENABLED': False,
    'PCAP_ENABLED': False,
    
    # Real-time Monitoring
    'WEBSOCKET_ENABLED': False,
    'WEBSOCKET_PORT': 8001
}

# ===== Logging Configuration =====
LOGGING_CONFIG = {
    'LEVEL': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    'LOG_TO_FILE': True,
    'LOG_FILE': 'app.log',
    'LOG_TO_CONSOLE': True,
    'LOG_FORMAT': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'MAX_LOG_SIZE_MB': 10,
    'BACKUP_COUNT': 5
}

# ===== Integration Settings =====
INTEGRATION_CONFIG = {
    # SIEM Integration
    'SIEM_ENABLED': False,
    'SIEM_TYPE': 'splunk',  # splunk, elk, qradar
    'SIEM_ENDPOINT': 'https://splunk.company.com:8088',
    'SIEM_TOKEN': 'your-hec-token',
    
    # Webhook Notifications
    'WEBHOOK_ENABLED': False,
    'WEBHOOK_URLS': [
        'https://hooks.slack.com/services/YOUR/WEBHOOK/URL',
        'https://discord.com/api/webhooks/YOUR/WEBHOOK'
    ],
    
    # Threat Intelligence Platforms
    'MISP_ENABLED': False,
    'MISP_URL': 'https://misp.company.com',
    'MISP_API_KEY': 'your-misp-api-key'
}

# ===== PayPal Configuration (Optional) =====
PAYPAL_CONFIG = {
    'ENABLED': False,  # Set to True if using PayPal integration
    'CLIENT_ID': 'your-paypal-client-id',
    'CLIENT_SECRET': 'your-paypal-client-secret',
    'MODE': 'sandbox'  # sandbox or live
}

# ===== Development/Testing Settings =====
DEV_CONFIG = {
    'DEMO_MODE': True,  # Use simulated results when API keys not available
    'TEST_MODE': False,
    'SKIP_AUTH': False,  # WARNING: Only for development
    'DEBUG_SQL': False,
    'PROFILING_ENABLED': False
}

# ===== Export Configuration =====
def get_config():
    """Get all configuration as a dictionary"""
    return {
        'flask': FLASK_CONFIG,
        'database': DATABASE_CONFIG,
        'virustotal': VIRUSTOTAL_CONFIG,
        'email': EMAIL_CONFIG,
        'pdf': PDF_CONFIG,
        'audit': AUDIT_CONFIG,
        'sandbox': SANDBOX_CONFIG,
        'ioc': IOC_CONFIG,
        'threat_intel': THREAT_INTEL_CONFIG,
        'security': SECURITY_CONFIG,
        'performance': PERFORMANCE_CONFIG,
        'advanced': ADVANCED_CONFIG,
        'logging': LOGGING_CONFIG,
        'integration': INTEGRATION_CONFIG,
        'paypal': PAYPAL_CONFIG,
        'dev': DEV_CONFIG
    }

# ===== Validation =====
def validate_config():
    """Validate configuration"""
    errors = []
    
    # Check required fields
    if VIRUSTOTAL_CONFIG['ENABLED'] and VIRUSTOTAL_CONFIG['API_KEY'] == 'YOUR_VIRUSTOTAL_API_KEY_HERE':
        errors.append("VirusTotal API key not configured (will use demo mode)")
    
    if EMAIL_CONFIG['ENABLED'] and EMAIL_CONFIG['SENDER_PASSWORD'] == 'your-app-password':
        errors.append("Email password not configured (will use demo mode)")
    
    # Check file paths
    import os
    if not os.path.exists(PDF_CONFIG['OUTPUT_DIR']):
        os.makedirs(PDF_CONFIG['OUTPUT_DIR'])
        
    if not os.path.exists(SANDBOX_CONFIG['TEMP_DIR']):
        os.makedirs(SANDBOX_CONFIG['TEMP_DIR'])
    
    if errors:
        print("⚠️  Configuration warnings:")
        for error in errors:
            print(f"  - {error}")
    else:
        print("✅ Configuration validated successfully")
    
    return len(errors) == 0

if __name__ == '__main__':
    print("=" * 60)
    print("BankSecure Configuration")
    print("=" * 60)
    validate_config()
    print("\nTo use this configuration:")
    print("1. Copy config_template.py to config.py")
    print("2. Update API keys and credentials")
    print("3. Import in server.py: from config import *")
    print("=" * 60)

