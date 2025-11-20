#!/usr/bin/env python3
"""
Test script to verify email validation functionality
"""

from mailsend import EmailValidator

def test_email_validation():
    """Test various email addresses with the validator."""
    
    test_cases = [
        # (email, expected_syntax_valid, description)
        ("test@example.com", True, "Valid standard email"),
        ("user.name+tag@example.co.uk", True, "Valid email with special chars"),
        ("admin@subdomain.example.com", True, "Valid email with subdomain"),
        ("invalid-email", False, "Missing @ symbol"),
        ("@nodomain.com", False, "Missing local part"),
        ("test@", False, "Missing domain"),
        ("test @example.com", False, "Space in email"),
        ("test@.com", False, "Domain starts with dot"),
        ("", False, "Empty email"),
        ("test@test", False, "No TLD"),
    ]
    
    validator = EmailValidator()
    
    print("Testing Email Validation\n")
    print("=" * 80)
    
    passed = 0
    failed = 0
    
    for email, expected_syntax, description in test_cases:
        syntax_valid = validator.validate_syntax(email)
        
        # Test syntax validation
        if syntax_valid == expected_syntax:
            status = "✓ PASS"
            passed += 1
        else:
            status = "✗ FAIL"
            failed += 1
        
        print(f"{status} | {description}")
        print(f"     Email: '{email}'")
        print(f"     Expected syntax valid: {expected_syntax}, Got: {syntax_valid}")
        
        # If syntax is valid, also test MX validation
        if syntax_valid:
            mx_valid = validator.validate_domain_mx(email)
            print(f"     MX Records Valid: {mx_valid}")
        
        print()
    
    print("=" * 80)
    print(f"\nTest Results: {passed} passed, {failed} failed out of {len(test_cases)} tests")
    
    return failed == 0


if __name__ == "__main__":
    success = test_email_validation()
    exit(0 if success else 1)
