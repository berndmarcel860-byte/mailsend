# Mail Sender with Email Validation

A Python script for sending emails to multiple recipients with built-in email validation to prevent bounces.

## Features

- ✉️ **Bulk Email Sending**: Send emails to multiple recipients from a text file
- ✅ **Email Validation**: Validates email syntax and domain MX records before sending
- 🚫 **Bounce Prevention**: Skips invalid emails to avoid bounce backs
- 📊 **Detailed Reporting**: Shows validation results and sending status for each email
- ⚙️ **SMTP Configuration**: Pre-configured for mail.smtp2go.com with TLS
- 🎨 **HTML Email Templates**: Professional HTML email formatting with customizable templates
- 🛡️ **Spam Word Filtering**: Automatic detection and filtering of common spam trigger words

## Requirements

- Python 3.6 or higher
- dnspython library

## Installation

1. Clone the repository:
```bash
git clone https://github.com/berndmarcel860-byte/mailsend.git
cd mailsend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Create a text file with email addresses (one per line):

```txt
user1@example.com
user2@gmail.com
admin@company.com
```

Run the script:

```bash
python mailsend.py emails.txt
```

### With Custom Subject and Body

```bash
python mailsend.py emails.txt "Your Subject" "Your email body text"
```

### Example

```bash
python mailsend.py emails.txt "Welcome!" "Thank you for subscribing to our newsletter."
```

## Email Validation

The script performs two levels of validation:

1. **Syntax Validation**: Checks if the email format is correct using regex
2. **Domain Validation**: Verifies that the domain has valid MX (Mail Exchange) records

Emails that fail validation are automatically skipped and will not be sent to prevent bounces.

## HTML Email Templates

The script includes a professional HTML email template (`email_template.html`) that makes your emails look polished and professional.

### Features:
- Responsive design that works on all devices
- Clean, modern styling with customizable colors
- Automatic paragraph formatting
- Footer section for unsubscribe/contact information

### Customizing the Template:

Edit `email_template.html` to change:
- Colors (search for `#4CAF50` to change the accent color)
- Fonts and styling
- Layout and structure

The template uses the following placeholders:
- `{{SUBJECT}}` - Email subject line
- `{{BODY}}` - Email body content (auto-formatted)
- `{{FOOTER_TEXT}}` - Footer text (e.g., unsubscribe info)

## Spam Word Filtering

The script automatically detects and filters common spam trigger words to improve email deliverability.

### How it works:
1. Checks subject and body for spam words from `spam_words.txt`
2. Warns you when spam words are detected
3. Automatically replaces spam words with `[FILTERED]`

### Customizing Spam Words:

Edit `spam_words.txt` to add or remove words. Format:
```txt
# Comments start with #
free
click here
buy now
limited time
```

### Example:
```
Subject: "Special FREE offer"
→ Filtered to: "Special [FILTERED] offer"
```

To disable spam filtering:
```python
sender = MailSender(server, port, user, pass, enable_spam_filter=False)
```

## Configuration

The SMTP settings are configured in the `mailsend.py` file:

```python
SMTP_SERVER = "mail.smtp2go.com"
SMTP_PORT = 587
SMTP_USER = "verlustrueckholung.de"
SMTP_PASS = "E7pgRsENkq4zc7eE"
```

To use different SMTP credentials, edit these values in the script.

## Output Example

```
Reading emails from: emails.txt
Found 6 email addresses in file.

Validating email addresses...
✓ user1@example.com - Valid
✓ user2@gmail.com - Valid
✗ invalid-email - Invalid syntax
✗ @nodomain.com - Invalid syntax
✓ admin@company.com - Valid
✗ test@ - Invalid syntax

============================================================
Validation Summary:
Total emails: 6
Valid emails: 3
Invalid emails: 3
============================================================

Skipping invalid emails:
  - invalid-email: Invalid syntax
  - @nodomain.com: Invalid syntax
  - test@: Invalid syntax

Sending emails to 3 valid recipients...

[1/3] Sending to user1@example.com... ✓ Success
[2/3] Sending to user2@gmail.com... ✓ Success
[3/3] Sending to admin@company.com... ✓ Success

============================================================
Sending Summary:
Successfully sent: 3
Failed to send: 0
============================================================
```

## Features Explained

### Email File Format

- One email address per line
- Lines starting with `#` are treated as comments and ignored
- Empty lines are ignored
- Whitespace is automatically trimmed

### Bounce Prevention

The script validates emails before sending using:
- Regex pattern matching for syntax
- DNS MX record lookup to verify domain validity
- Only emails that pass both checks are sent

### Rate Limiting

A 0.5 second delay is added between emails to prevent rate limiting by the SMTP server.

## Troubleshooting

**Problem**: `ModuleNotFoundError: No module named 'dns'`
- **Solution**: Install dependencies with `pip install -r requirements.txt`

**Problem**: Authentication failed
- **Solution**: Verify SMTP credentials in the script are correct

**Problem**: Connection timeout
- **Solution**: Check your internet connection and firewall settings for port 587

**Problem**: All emails marked as invalid
- **Solution**: Check your DNS settings and internet connection for MX record lookups

## Security Notes

⚠️ **Warning**: The SMTP credentials are hardcoded in the script. For production use:
- Use environment variables or a config file
- Never commit credentials to public repositories
- Consider using OAuth2 authentication if available

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.