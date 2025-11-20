#!/usr/bin/env python3
"""
Mail Sender with Email Validation
Sends emails to multiple recipients from a text file with validation to prevent bounces.
"""

import smtplib
import re
import dns.resolver
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Tuple
import sys
import time

# SMTP Configuration
SMTP_SERVER = "mail.smtp2go.com"
SMTP_PORT = 587
SMTP_USER = "verlustrueckholung.de"
SMTP_PASS = "E7pgRsENkq4zc7eE"

class EmailValidator:
    """Validates email addresses using syntax and DNS checks."""
    
    @staticmethod
    def validate_syntax(email: str) -> bool:
        """Validate email syntax using regex."""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_domain_mx(email: str) -> bool:
        """Validate that the email domain has valid MX records."""
        try:
            domain = email.split('@')[1]
            mx_records = dns.resolver.resolve(domain, 'MX')
            return len(mx_records) > 0
        except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers, 
                IndexError, Exception):
            return False
    
    @classmethod
    def is_valid(cls, email: str) -> Tuple[bool, str]:
        """
        Comprehensive email validation.
        Returns (is_valid, reason)
        """
        email = email.strip()
        
        if not email:
            return False, "Empty email"
        
        if not cls.validate_syntax(email):
            return False, "Invalid syntax"
        
        if not cls.validate_domain_mx(email):
            return False, "Invalid domain or no MX records"
        
        return True, "Valid"


class MailSender:
    """Handles sending emails via SMTP with validation."""
    
    def __init__(self, smtp_server: str, smtp_port: int, username: str, password: str):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.validator = EmailValidator()
    
    def read_emails_from_file(self, filename: str) -> List[str]:
        """Read email addresses from a text file (one per line)."""
        try:
            with open(filename, 'r') as f:
                emails = [
                    line.strip() 
                    for line in f 
                    if line.strip() and not line.strip().startswith('#')
                ]
            return emails
        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
            return []
        except Exception as e:
            print(f"Error reading file: {e}")
            return []
    
    def validate_emails(self, emails: List[str]) -> Tuple[List[str], List[Tuple[str, str]]]:
        """
        Validate a list of emails.
        Returns (valid_emails, invalid_emails_with_reasons)
        """
        valid_emails = []
        invalid_emails = []
        
        print("\nValidating email addresses...")
        for email in emails:
            is_valid, reason = self.validator.is_valid(email)
            if is_valid:
                valid_emails.append(email)
                print(f"✓ {email} - Valid")
            else:
                invalid_emails.append((email, reason))
                print(f"✗ {email} - {reason}")
        
        return valid_emails, invalid_emails
    
    def send_email(self, to_email: str, subject: str, body: str, 
                   from_email: str = None) -> bool:
        """Send an email to a single recipient."""
        if from_email is None:
            from_email = self.username
        
        try:
            # Create message
            msg = MIMEMultipart()
            msg['From'] = from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Connect to SMTP server and send
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)
            
            return True
        except Exception as e:
            print(f"Error sending to {to_email}: {e}")
            return False
    
    def send_bulk_emails(self, emails: List[str], subject: str, body: str, 
                        from_email: str = None, delay: float = 0.5):
        """
        Send emails to multiple recipients with validation.
        
        Args:
            emails: List of email addresses
            subject: Email subject
            body: Email body
            from_email: Sender email (defaults to SMTP username)
            delay: Delay between emails in seconds to avoid rate limiting
        """
        # Validate all emails first
        valid_emails, invalid_emails = self.validate_emails(emails)
        
        print(f"\n{'='*60}")
        print(f"Validation Summary:")
        print(f"Total emails: {len(emails)}")
        print(f"Valid emails: {len(valid_emails)}")
        print(f"Invalid emails: {len(invalid_emails)}")
        print(f"{'='*60}\n")
        
        if invalid_emails:
            print("Skipping invalid emails:")
            for email, reason in invalid_emails:
                print(f"  - {email}: {reason}")
            print()
        
        if not valid_emails:
            print("No valid emails to send. Exiting.")
            return
        
        # Send to valid emails only
        print(f"Sending emails to {len(valid_emails)} valid recipients...\n")
        successful = 0
        failed = 0
        
        for i, email in enumerate(valid_emails, 1):
            print(f"[{i}/{len(valid_emails)}] Sending to {email}...", end=" ")
            if self.send_email(email, subject, body, from_email):
                print("✓ Success")
                successful += 1
            else:
                print("✗ Failed")
                failed += 1
            
            # Add delay between emails to avoid rate limiting
            if i < len(valid_emails):
                time.sleep(delay)
        
        print(f"\n{'='*60}")
        print(f"Sending Summary:")
        print(f"Successfully sent: {successful}")
        print(f"Failed to send: {failed}")
        print(f"{'='*60}")


def main():
    """Main function to run the email sender."""
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("Usage: python mailsend.py <emails_file.txt> [subject] [body]")
        print("\nExample:")
        print("  python mailsend.py emails.txt")
        print('  python mailsend.py emails.txt "Test Subject" "Test Body"')
        sys.exit(1)
    
    emails_file = sys.argv[1]
    subject = sys.argv[2] if len(sys.argv) > 2 else "Test Email"
    body = sys.argv[3] if len(sys.argv) > 3 else "This is a test email sent via mailsend.py"
    
    # Initialize mail sender
    sender = MailSender(SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASS)
    
    # Read emails from file
    print(f"Reading emails from: {emails_file}")
    emails = sender.read_emails_from_file(emails_file)
    
    if not emails:
        print("No emails found in file.")
        sys.exit(1)
    
    print(f"Found {len(emails)} email addresses in file.")
    
    # Send bulk emails with validation
    sender.send_bulk_emails(emails, subject, body)


if __name__ == "__main__":
    main()
