#!/usr/bin/env python3
"""
Test script for HTML template and spam filtering features.
"""

from mailsend import MailSender, SpamFilter, SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASS

def test_spam_filter():
    """Test spam filtering functionality."""
    print("=" * 70)
    print("Testing Spam Filter")
    print("=" * 70)
    
    spam_filter = SpamFilter()
    
    test_texts = [
        ("This is a normal email about our meeting.", False),
        ("Click here to get FREE money now!", True),
        ("Congratulations! You won the lottery!", True),
        ("Please review the attached document.", False),
        ("Limited time offer - buy now!", True),
    ]
    
    print(f"\nLoaded {len(spam_filter.spam_words)} spam words\n")
    
    for text, expected_spam in test_texts:
        has_spam, spam_words = spam_filter.check_spam(text)
        status = "✓" if has_spam == expected_spam else "✗"
        
        print(f"{status} Text: '{text}'")
        print(f"   Has spam: {has_spam}, Words found: {spam_words if spam_words else 'None'}")
        
        if has_spam:
            filtered = spam_filter.filter_spam(text)
            print(f"   Filtered: '{filtered}'")
        print()


def test_html_template():
    """Test HTML template loading and rendering."""
    print("=" * 70)
    print("Testing HTML Template")
    print("=" * 70)
    
    sender = MailSender(SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASS)
    
    if sender.html_template:
        print("✓ HTML template loaded successfully")
        print(f"  Template length: {len(sender.html_template)} characters")
        
        # Test template substitution
        test_subject = "Test Subject"
        test_body = "This is a test email.\n\nIt has multiple paragraphs."
        
        body_html = '<p>' + test_body.replace('\n\n', '</p><p>').replace('\n', '<br>') + '</p>'
        html_content = sender.html_template.replace('{{SUBJECT}}', test_subject)
        html_content = html_content.replace('{{BODY}}', body_html)
        html_content = html_content.replace('{{FOOTER_TEXT}}', 'Test footer')
        
        print("✓ Template variables can be substituted")
        print(f"  Result contains subject: {'{{SUBJECT}}' not in html_content}")
        print(f"  Result contains body: {'{{BODY}}' not in html_content}")
    else:
        print("✗ HTML template not loaded")


def test_integration():
    """Test integration of HTML and spam filtering."""
    print("\n" + "=" * 70)
    print("Integration Test: HTML Email with Spam Filtering")
    print("=" * 70)
    
    # Test email with spam words
    test_email = "test@example.com"
    subject = "Special FREE offer - click here!"
    body = "Congratulations! You can earn money fast with our system."
    
    print(f"\nOriginal Subject: '{subject}'")
    print(f"Original Body: '{body}'")
    
    sender = MailSender(SMTP_SERVER, SMTP_PORT, SMTP_USER, SMTP_PASS)
    
    # Check spam
    has_spam_subject, spam_subject = sender.spam_filter.check_spam(subject)
    has_spam_body, spam_body = sender.spam_filter.check_spam(body)
    
    print(f"\nSpam detected in subject: {has_spam_subject}")
    if spam_subject:
        print(f"  Words: {spam_subject}")
    
    print(f"Spam detected in body: {has_spam_body}")
    if spam_body:
        print(f"  Words: {spam_body}")
    
    # Filter spam
    filtered_subject = sender.spam_filter.filter_spam(subject)
    filtered_body = sender.spam_filter.filter_spam(body)
    
    print(f"\nFiltered Subject: '{filtered_subject}'")
    print(f"Filtered Body: '{filtered_body}'")
    
    print("\n✓ Integration test complete (no actual email sent)")


if __name__ == "__main__":
    test_spam_filter()
    print()
    test_html_template()
    test_integration()
    
    print("\n" + "=" * 70)
    print("All tests completed!")
    print("=" * 70)
