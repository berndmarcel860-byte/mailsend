# Quick Start Guide

## Installation

```bash
# Clone the repository
git clone https://github.com/berndmarcel860-byte/mailsend.git
cd mailsend

# Install dependencies
pip install -r requirements.txt
```

## Basic Usage

### 1. Prepare your email list

Create a text file with email addresses (one per line):

```txt
recipient1@example.com
recipient2@gmail.com
recipient3@company.com
```

### 2. Send emails

```bash
python mailsend.py emails.txt "Your Subject" "Your message body"
```

### 3. Try the demo (no emails sent)

```bash
python demo.py
```

## Features

✅ **Automatic Validation** - Validates syntax and DNS/MX records before sending
✅ **Bounce Prevention** - Skips invalid emails automatically
✅ **HTML Templates** - Professional email formatting with HTML
✅ **Spam Filtering** - Detects and filters spam trigger words
✅ **Detailed Reports** - Shows validation results and sending status
✅ **Comment Support** - Lines starting with # are ignored in email files

## Example Output

```
Reading emails from: emails.txt
Found 6 email addresses in file.

Validating email addresses...
✓ user@gmail.com - Valid
✓ admin@yahoo.com - Valid
✗ invalid-email - Invalid syntax
✗ @nodomain.com - Invalid syntax

============================================================
Validation Summary:
Total emails: 6
Valid emails: 2
Invalid emails: 4
============================================================

Sending emails to 2 valid recipients...
[1/2] Sending to user@gmail.com... ✓ Success
[2/2] Sending to admin@yahoo.com... ✓ Success
```

## Configuration

The SMTP settings are in `mailsend.py`:
- Server: mail.smtp2go.com
- Port: 587 (TLS)
- User: verlustrueckholung.de
- Pass: E7pgRsENkq4zc7eE

## Testing

Run validation tests without sending:
```bash
python test_validation.py
```

Test HTML templates and spam filtering:
```bash
python test_html_spam.py
```

## Need Help?

See the full [README.md](README.md) for detailed documentation.
