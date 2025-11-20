#!/usr/bin/env python3
"""
Demo script showing email validation without actually sending emails.
This is useful for testing the validation logic.
"""

from mailsend import MailSender, SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASS

def demo_validation():
    """Demonstrate email validation capabilities."""
    
    print("=" * 70)
    print("Email Validation Demo")
    print("=" * 70)
    
    # Sample emails to test
    test_emails = [
        "valid.email@gmail.com",
        "another@yahoo.com",
        "test@example.com",
        "invalid-email",  # Missing @ and domain
        "@nodomain.com",  # Missing local part
        "test@",  # Missing domain
        "spaces in@email.com",  # Invalid spaces
        "admin@company.org",
        "user+tag@service.io",
    ]
    
    print(f"\nTesting {len(test_emails)} email addresses:\n")
    
    # Create mail sender instance
    sender = MailSender(SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASS)
    
    # Validate emails
    valid_emails, invalid_emails = sender.validate_emails(test_emails)
    
    print(f"\n{'=' * 70}")
    print("Validation Results:")
    print(f"{'=' * 70}")
    print(f"✓ Valid emails: {len(valid_emails)}")
    print(f"✗ Invalid emails: {len(invalid_emails)}")
    
    if valid_emails:
        print(f"\nValid emails that would be sent:")
        for email in valid_emails:
            print(f"  ✓ {email}")
    
    if invalid_emails:
        print(f"\nInvalid emails that would be skipped:")
        for email, reason in invalid_emails:
            print(f"  ✗ {email} - {reason}")
    
    print(f"\n{'=' * 70}")
    print("This was a validation-only demo. No emails were sent.")
    print("To send actual emails, use: python mailsend.py emails.txt")
    print("=" * 70)


if __name__ == "__main__":
    demo_validation()
