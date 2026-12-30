#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Setup Email Configuration
Script tương tác để cấu hình email cho BankSecure
"""

import os
import sys
import re
import getpass

def print_header():
    """In header"""
    print("\n" + "="*60)
    print("📧  BANKSECURE EMAIL CONFIGURATION SETUP")
    print("="*60 + "\n")

def validate_email(email):
    """Kiểm tra email hợp lệ"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def test_smtp_connection(smtp_server, smtp_port, email, password, use_tls=True):
    """Test kết nối SMTP"""
    import smtplib
    from email.mime.text import MIMEText
    
    try:
        print(f"\n🔍 Testing connection to {smtp_server}:{smtp_port}...")
        
        with smtplib.SMTP(smtp_server, smtp_port, timeout=10) as server:
            if use_tls:
                server.starttls()
            
            print("✓ Connected to SMTP server")
            
            print(f"✓ Attempting authentication as {email}...")
            server.login(email, password)
            print("✓ Authentication successful!")
            
            # Test gửi email test (không thật sự gửi)
            print("✓ SMTP configuration is valid!")
            return True
            
    except smtplib.SMTPAuthenticationError:
        print("✗ Authentication failed!")
        print("  → Check your email and password")
        print("  → For Gmail, make sure you're using App Password, not regular password")
        return False
    except smtplib.SMTPException as e:
        print(f"✗ SMTP error: {str(e)}")
        return False
    except Exception as e:
        print(f"✗ Connection error: {str(e)}")
        return False

def setup_gmail():
    """Cấu hình Gmail"""
    print("\n📧 GMAIL CONFIGURATION")
    print("-" * 60)
    print("\n⚠️  IMPORTANT: You need Gmail App Password!")
    print("1. Go to: https://myaccount.google.com/")
    print("2. Security → 2-Step Verification (enable if not already)")
    print("3. Security → App passwords")
    print("4. Select app: Mail, Select device: Windows Computer")
    print("5. Copy the 16-character password\n")
    
    input("Press Enter when you have your App Password ready...")
    
    # Nhập email
    while True:
        email = input("\nYour Gmail address: ").strip()
        if validate_email(email):
            break
        print("✗ Invalid email format. Try again.")
    
    # Nhập App Password
    print("\nGmail App Password (16 characters, no spaces):")
    password = getpass.getpass("Password: ").strip().replace(" ", "")
    
    if len(password) != 16:
        print("⚠️  Warning: App Password should be 16 characters")
        confirm = input("Continue anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            return None
    
    config = {
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'sender_email': email,
        'sender_password': password,
        'use_tls': True
    }
    
    # Test connection
    print("\n🧪 Testing Gmail configuration...")
    if test_smtp_connection(**config):
        return config
    else:
        print("\n❌ Gmail configuration failed!")
        retry = input("Try again? (y/n): ").strip().lower()
        if retry == 'y':
            return setup_gmail()
        return None

def setup_outlook():
    """Cấu hình Outlook/Hotmail"""
    print("\n📧 OUTLOOK/HOTMAIL CONFIGURATION")
    print("-" * 60)
    
    # Chọn loại
    print("\n1. Outlook (@outlook.com)")
    print("2. Hotmail (@hotmail.com)")
    print("3. Other Microsoft email")
    
    choice = input("\nSelect (1-3): ").strip()
    
    if choice == '1':
        smtp_server = 'smtp-mail.outlook.com'
    elif choice == '2':
        smtp_server = 'smtp.live.com'
    else:
        smtp_server = input("SMTP server: ").strip()
    
    # Nhập email
    while True:
        email = input("\nYour email address: ").strip()
        if validate_email(email):
            break
        print("✗ Invalid email format. Try again.")
    
    # Nhập password
    password = getpass.getpass("Password: ").strip()
    
    config = {
        'smtp_server': smtp_server,
        'smtp_port': 587,
        'sender_email': email,
        'sender_password': password,
        'use_tls': True
    }
    
    # Test connection
    print("\n🧪 Testing Outlook configuration...")
    if test_smtp_connection(**config):
        return config
    else:
        print("\n❌ Outlook configuration failed!")
        return None

def setup_custom():
    """Cấu hình SMTP tùy chỉnh"""
    print("\n📧 CUSTOM SMTP CONFIGURATION")
    print("-" * 60)
    
    smtp_server = input("\nSMTP Server: ").strip()
    smtp_port = int(input("SMTP Port (default 587): ").strip() or "587")
    
    while True:
        email = input("Sender Email: ").strip()
        if validate_email(email):
            break
        print("✗ Invalid email format. Try again.")
    
    password = getpass.getpass("Password: ").strip()
    
    use_tls = input("Use TLS? (y/n, default y): ").strip().lower() != 'n'
    
    config = {
        'smtp_server': smtp_server,
        'smtp_port': smtp_port,
        'sender_email': email,
        'sender_password': password,
        'use_tls': use_tls
    }
    
    # Test connection
    print("\n🧪 Testing SMTP configuration...")
    if test_smtp_connection(**config):
        return config
    else:
        print("\n❌ SMTP configuration failed!")
        return None

def update_email_alerter(config):
    """Cập nhật file email_alerter.py"""
    try:
        # Đọc file hiện tại
        with open('email_alerter.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Backup
        with open('email_alerter.py.backup', 'w', encoding='utf-8') as f:
            f.write(content)
        
        print("\n✓ Created backup: email_alerter.py.backup")
        
        # Tìm và thay thế trong __init__
        import_section = content.find('def __init__(')
        if import_section == -1:
            print("✗ Could not find __init__ method")
            return False
        
        # Tìm DEFAULT_ALERT_CONFIG
        config_section = content.find('DEFAULT_ALERT_CONFIG = {')
        if config_section == -1:
            print("✗ Could not find DEFAULT_ALERT_CONFIG")
            return False
        
        # Thay thế trong __init__
        lines = content.split('\n')
        new_lines = []
        in_init = False
        
        for line in lines:
            if 'def __init__(' in line:
                in_init = True
                new_lines.append(line)
            elif in_init and 'self.sender_email = sender_email or' in line:
                new_lines.append(f'        self.sender_email = sender_email or "{config["sender_email"]}"')
            elif in_init and 'self.sender_password = sender_password or' in line:
                new_lines.append(f'        self.sender_password = sender_password or "{config["sender_password"]}"')
            elif in_init and 'self.demo_mode' in line:
                in_init = False
                new_lines.append(line)
            else:
                new_lines.append(line)
        
        # Thay thế DEFAULT_ALERT_CONFIG
        new_content = '\n'.join(new_lines)
        
        # Thay thế trong DEFAULT_ALERT_CONFIG
        config_lines = []
        in_config = False
        for line in new_lines:
            if 'DEFAULT_ALERT_CONFIG = {' in line:
                in_config = True
                config_lines.append(line)
            elif in_config and "'smtp_server':" in line:
                config_lines.append(f"    'smtp_server': '{config['smtp_server']}',")
            elif in_config and "'smtp_port':" in line:
                config_lines.append(f"    'smtp_port': {config['smtp_port']},")
            elif in_config and "'sender_email':" in line:
                config_lines.append(f"    'sender_email': '{config['sender_email']}',")
            elif in_config and "'sender_password':" in line:
                config_lines.append(f"    'sender_password': '{config['sender_password']}',")
            elif in_config and "'admin_emails':" in line:
                config_lines.append(f"    'admin_emails': ['{config['sender_email']}'],")
            elif in_config and '}' in line and len(line.strip()) == 1:
                in_config = False
                config_lines.append(line)
            else:
                config_lines.append(line)
        
        # Ghi lại file
        new_content = '\n'.join(config_lines)
        with open('email_alerter.py', 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print("✓ Updated email_alerter.py successfully!")
        return True
        
    except Exception as e:
        print(f"✗ Error updating file: {str(e)}")
        return False

def create_env_file(config):
    """Tạo file .env"""
    try:
        env_content = f"""# BankSecure Email Configuration
# Generated by setup_email.py

SMTP_EMAIL={config['sender_email']}
SMTP_PASSWORD={config['sender_password']}
SMTP_SERVER={config['smtp_server']}
SMTP_PORT={config['smtp_port']}
USE_TLS={'True' if config['use_tls'] else 'False'}

# Alert threshold (0-100)
ALERT_THRESHOLD=70
"""
        
        with open('.env', 'w', encoding='utf-8') as f:
            f.write(env_content)
        
        print("✓ Created .env file")
        return True
        
    except Exception as e:
        print(f"✗ Error creating .env file: {str(e)}")
        return False

def main():
    """Main function"""
    print_header()
    
    print("Select email provider:")
    print("1. Gmail (Recommended)")
    print("2. Outlook/Hotmail")
    print("3. Custom SMTP")
    print("4. Skip (Use Demo Mode)")
    
    choice = input("\nYour choice (1-4): ").strip()
    
    config = None
    
    if choice == '1':
        config = setup_gmail()
    elif choice == '2':
        config = setup_outlook()
    elif choice == '3':
        config = setup_custom()
    elif choice == '4':
        print("\n✓ Skipping email setup. System will run in Demo Mode.")
        print("  Emails will be logged but not actually sent.")
        return 0
    else:
        print("✗ Invalid choice")
        return 1
    
    if not config:
        print("\n❌ Email setup failed!")
        return 1
    
    # Hiển thị config
    print("\n" + "="*60)
    print("📧 EMAIL CONFIGURATION SUMMARY")
    print("="*60)
    print(f"SMTP Server:    {config['smtp_server']}:{config['smtp_port']}")
    print(f"Sender Email:   {config['sender_email']}")
    print(f"Password:       {'*' * len(config['sender_password'])}")
    print(f"TLS Enabled:    {config['use_tls']}")
    print("="*60)
    
    # Xác nhận
    confirm = input("\nSave this configuration? (y/n): ").strip().lower()
    if confirm != 'y':
        print("✗ Configuration not saved")
        return 1
    
    # Lưu cấu hình
    print("\n📝 Saving configuration...")
    
    # Method 1: Update email_alerter.py directly
    update_choice = input("\n1. Update email_alerter.py directly\n2. Create .env file (recommended for security)\n\nChoose method (1-2): ").strip()
    
    if update_choice == '1':
        if update_email_alerter(config):
            print("\n✅ Configuration saved successfully!")
        else:
            print("\n⚠️  Configuration partially saved. Please check email_alerter.py manually.")
    else:
        if create_env_file(config):
            print("\n✅ .env file created successfully!")
            print("\n⚠️  Next steps:")
            print("1. Install python-dotenv: pip install python-dotenv")
            print("2. Update email_alerter.py to load from .env (see EMAIL_CONFIG.md)")
        else:
            print("\n❌ Failed to create .env file")
            return 1
    
    print("\n" + "="*60)
    print("🎉 SETUP COMPLETE!")
    print("="*60)
    print("\n✓ Email configuration is ready")
    print("✓ Start the server: python server.py")
    print("✓ Login and upload a file to test email delivery")
    print("\n📚 For more information, see: EMAIL_CONFIG.md")
    print("="*60 + "\n")
    
    return 0

if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n✗ Setup cancelled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n✗ Unexpected error: {str(e)}")
        sys.exit(1)

