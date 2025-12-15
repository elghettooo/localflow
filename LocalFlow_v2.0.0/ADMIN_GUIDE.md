# LocalFlow PRO License - Admin Guide

## Setup Instructions

### 1. Email Configuration

To send license keys automatically, you need to configure email settings:

#### Using Gmail (Recommended)

1. **Enable 2-Factor Authentication** on your Gmail account
2. **Generate App Password**:
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and your device
   - Copy the generated 16-character password

3. **Configure LocalFlow**:
   - Copy `.env.example` to `.env`
   - Edit `.env` and add your credentials:
   ```
   SENDER_EMAIL=your-email@gmail.com
   SENDER_PASSWORD=your-16-char-app-password
   ```

#### Using Other Email Providers

Update `.env` with your SMTP settings:
```
SENDER_EMAIL=your-email@example.com
SENDER_PASSWORD=your-password
SMTP_SERVER=smtp.example.com
SMTP_PORT=587
```

### 2. Ko-fi Configuration

Update your Ko-fi username in `.env`:
```
KOFI_USERNAME=elghetto
LICENSE_PRICE=10.0
```

---

## Processing Payments

### Method 1: Interactive Admin Tool (Recommended)

1. **Run the admin tool**:
   ```bash
   python admin_tool.py
   ```

2. **Select option 1** (Process payment email)

3. **Paste the Ko-fi email notification**:
   - Copy the entire email from Ko-fi
   - Paste it into the terminal
   - Press Enter twice when done

4. **The tool will**:
   - Extract the machine ID from the email
   - Extract customer email and name
   - Generate the license key
   - Send it to the customer automatically
   - Save the payment record

### Method 2: From Email File

Save the Ko-fi notification email to a text file, then run:
```bash
python admin_tool.py payment_email.txt
```

### Method 3: Manual Key Generation

If you just need to generate a key for a specific machine ID:

1. Run admin tool: `python admin_tool.py`
2. Select option 4
3. Enter the machine ID
4. Copy and manually send the generated key

---

## Admin Tool Features

### View Pending Payments
```bash
python admin_tool.py
# Select option 2
```

Shows all payments that haven't been processed yet.

### View Statistics
```bash
python admin_tool.py
# Select option 3
```

Shows:
- Total payments
- Verified payments
- Pending payments
- Total revenue

---

## Ko-fi Email Format

When a customer donates on Ko-fi, you'll receive an email like this:

```
Subject: You received a donation from John Doe

John Doe donated $10.00

Message: LocalFlow PRO License - Machine ID: abc123def456...

Email: john@example.com
```

The admin tool will automatically extract:
- Machine ID from the message
- Customer email
- Customer name
- Amount

---

## Customer Workflow

1. Customer opens LocalFlow → License tab
2. Clicks "Get PRO License"
3. Dialog shows their machine ID
4. Customer copies machine ID
5. Customer clicks "Open Ko-fi Payment Page"
6. Customer donates $10 on Ko-fi
7. Customer pastes machine ID in donation message
8. You receive Ko-fi email notification
9. You run admin tool and process the email
10. Customer receives license key via email
11. Customer enters key in LocalFlow to activate PRO

---

## Troubleshooting

### Email Not Sending

**Problem**: License key generated but email fails

**Solutions**:
1. Check `.env` file has correct credentials
2. Verify Gmail App Password is correct
3. Check internet connection
4. Manually copy the license key from terminal and send it yourself

### Machine ID Not Found

**Problem**: Admin tool can't extract machine ID from email

**Solutions**:
1. Make sure customer included machine ID in Ko-fi message
2. Manually ask customer for their machine ID
3. Use option 4 in admin tool to generate key manually

### Duplicate Payment

**Problem**: Customer already has a license for this machine

**Solution**:
- Admin tool will warn you
- You can choose to continue or cancel
- Check payment history first

---

## Database

All payments are stored in `payments.db` (SQLite database).

### Database Schema

```sql
CREATE TABLE payments (
    id INTEGER PRIMARY KEY,
    transaction_id TEXT UNIQUE,
    machine_id TEXT NOT NULL,
    amount REAL,
    payer_email TEXT,
    payer_name TEXT,
    payment_platform TEXT DEFAULT 'kofi',
    payment_date TIMESTAMP,
    license_key TEXT,
    status TEXT DEFAULT 'pending',
    created_at TIMESTAMP,
    processed_at TIMESTAMP,
    notes TEXT
);
```

### Backup Database

Regularly backup `payments.db`:
```bash
copy payments.db payments_backup_2024-12-15.db
```

---

## Security Best Practices

1. **Never commit `.env` file** to git (already in .gitignore)
2. **Use App Passwords** instead of real passwords
3. **Backup payment database** regularly
4. **Keep admin tool secure** - only you should run it
5. **Verify payments** before generating keys

---

## Support

If customers have issues:

1. **Invalid License Key**:
   - Check if machine ID matches
   - Regenerate key if needed
   - License keys are machine-specific

2. **Didn't Receive Email**:
   - Check spam folder
   - Verify email address in payment record
   - Manually resend key

3. **Want Refund**:
   - Process via Ko-fi dashboard
   - Mark payment as refunded in database
