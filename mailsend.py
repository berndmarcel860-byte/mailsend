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
from email.mime.base import MIMEBase
from typing import List, Tuple, Optional
import sys
import time
import os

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


class SpamFilter:
    """Filters out spam words from email content."""
    
    def __init__(self, spam_words_file: str = "spam_words.txt"):
        """Initialize spam filter with words from file."""
        self.spam_words = self._load_spam_words(spam_words_file)
    
    def _load_spam_words(self, filename: str) -> List[str]:
        """Load spam words from file."""
        spam_words = []
        try:
            # Try to load from current directory or script directory
            script_dir = os.path.dirname(os.path.abspath(__file__))
            paths = [filename, os.path.join(script_dir, filename)]
            
            for path in paths:
                if os.path.exists(path):
                    with open(path, 'r') as f:
                        for line in f:
                            line = line.strip()
                            if line and not line.startswith('#'):
                                spam_words.append(line.lower())
                    break
        except Exception as e:
            print(f"Warning: Could not load spam words file: {e}")
        
        return spam_words
    
    def check_spam(self, text: str) -> Tuple[bool, List[str]]:
        """
        Check if text contains spam words.
        Returns (has_spam, list_of_found_spam_words)
        """
        if not text:
            return False, []
        
        text_lower = text.lower()
        found_spam = []
        
        for spam_word in self.spam_words:
            if spam_word in text_lower:
                found_spam.append(spam_word)
        
        return len(found_spam) > 0, found_spam
    
    def filter_spam(self, text: str, replacement: str = "[FILTERED]") -> str:
        """Replace spam words in text with replacement string."""
        if not text:
            return text
        
        filtered_text = text
        for spam_word in self.spam_words:
            # Case-insensitive replacement
            pattern = re.compile(re.escape(spam_word), re.IGNORECASE)
            filtered_text = pattern.sub(replacement, filtered_text)
        
        return filtered_text


class MailSender:
    """Handles sending emails via SMTP with validation."""
    
    def __init__(self, smtp_server: str, smtp_port: int, username: str, password: str,
                 html_template: str = "email_template.html", 
                 enable_spam_filter: bool = True):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.username = username
        self.password = password
        self.validator = EmailValidator()
        self.spam_filter = SpamFilter() if enable_spam_filter else None
        self.html_template = self._load_template(html_template)
    
    def _load_template(self, template_file: str) -> Optional[str]:
        """Load HTML email template from file."""
        try:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            paths = [template_file, os.path.join(script_dir, template_file)]
            
            for path in paths:
                if os.path.exists(path):
                    with open(path, 'r') as f:
                        return f.read()
        except Exception as e:
            print(f"Warning: Could not load HTML template: {e}")
        
        return None
    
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
                   from_email: str = None, use_html: bool = True,
                   footer_text: str = "If you wish to unsubscribe, please contact us.") -> bool:
        """Send an email to a single recipient with optional HTML template and spam filtering."""
        if from_email is None:
            from_email = self.username
        
        try:
            # Check for spam in subject and body
            if self.spam_filter:
                has_spam_subject, spam_words_subject = self.spam_filter.check_spam(subject)
                has_spam_body, spam_words_body = self.spam_filter.check_spam(body)
                
                if has_spam_subject or has_spam_body:
                    all_spam_words = list(set(spam_words_subject + spam_words_body))
                    print(f"  Warning: Spam words detected: {', '.join(all_spam_words)}")
                    print(f"  Filtering spam words from content...")
                    subject = self.spam_filter.filter_spam(subject)
                    body = self.spam_filter.filter_spam(body)
            
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = from_email
            msg['To'] = to_email
            msg['Subject'] = subject
            
            # Always attach plain text version
            msg.attach(MIMEText(body, 'plain'))
            
            # Add HTML version if template is available and use_html is True
            if use_html and self.html_template:
                # Convert plain text body to HTML paragraphs
                body_html = '<p>' + body.replace('\n\n', '</p><p>').replace('\n', '<br>') + '</p>'
                
                # Replace template placeholders
                html_content = self.html_template.replace('{{SUBJECT}}', subject)
                html_content = html_content.replace('{{BODY}}', body_html)
                html_content = html_content.replace('{{FOOTER_TEXT}}', footer_text)
                
                msg.attach(MIMEText(html_content, 'html'))
            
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
