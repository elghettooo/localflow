# LocalFlow - Desktop Automation Suite

**Professional Windows desktop automation suite** with file operations, data management, document conversion, and **PRO license monetization via Ko-fi**.

[![License](https://img.shields.io/badge/License-Proprietary-blue.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows-blue.svg)](https://www.microsoft.com/windows)
[![Python](https://img.shields.io/badge/Python-3.8+-green.svg)](https://www.python.org/)

---

## ✨ Features

### 🗂️ File Management
- **Batch File Rename** - Rename multiple files with pattern support
- **Folder Watcher** - Auto-rename new files as they appear
- **Undo Support** - Safely undo rename operations
- **Pattern Variables** - Use {name}, {counter}, {date}, {time}, {ext}

### 📊 Data Entry & Sync
- **Offline Data Entry** - Track income, expenses, and transactions locally
- **SQLite Storage** - Fast, reliable local database
- **Import/Export** - CSV and JSON support
- **Statistics** - View summaries by category and date range

### 📄 Document Conversion
- **CSV to Excel/PDF** - Convert CSV files to professional formats
- **LibreOffice Integration** - Convert .doc, .docx, .odt to PDF
- **Batch Conversion** - Process multiple documents at once

### 💰 PRO License System
- **Ko-fi Integration** - Accept payments via Ko-fi donations
- **Automated License Delivery** - Email license keys automatically
- **Payment Tracking** - SQLite database for all transactions
- **Admin Tool** - CLI tool for processing payments
- **Offline Licensing** - Machine-specific license keys

---

## 📥 Installation

### For Users

1. Download `LocalFlow.exe` from releases
2. Run directly (no Python required)
3. Optional: Install LibreOffice for document conversion

### For Developers

```bash
# Clone repository
git clone https://github.com/yourusername/localflow.git
cd localflow

# Install dependencies
pip install -r requirements.txt

# Run GUI
python main.py

# Run CLI
python -m cli.main --help
```

---

## 💎 License Tiers

### FREE Tier
- ✅ Rename up to 50 files
- ✅ CSV up to 100 rows
- ✅ PDF with watermark
- ✅ Data entry: 50 entries
- ✅ LibreOffice integration

### PRO Tier ($10 one-time)
- ✅ **Unlimited file rename**
- ✅ **Unlimited CSV rows**
- ✅ **No watermark**
- ✅ **Unlimited data entries**
- ✅ **Priority support**
- ✅ **Lifetime license**

### How to Get PRO

**For Users:**
1. Open LocalFlow → License tab
2. Click "🚀 Get PRO License"
3. Copy your Machine ID
4. Donate $10 on Ko-fi with Machine ID in message
5. Receive license key via email (within 24 hours)
6. Activate in LocalFlow

**For Admins (Developers):**
See [Admin Setup](#-admin-setup-for-developers) below.

---

## 🚀 Quick Start

### GUI Mode

Run `LocalFlow.exe` or `python main.py`

**Tabs:**
1. **Batch Rename** - Preview and apply batch renames
2. **CSV Converter** - Convert CSV to Excel/PDF
3. **📊 Data** - Data entry and management
4. **📄 LibreOffice** - Document conversion
5. **License** - Get PRO license or activate

### CLI Mode

```bash
# File renaming
localflow preview ./files "{name}_{counter}"
localflow run ./files "{name}_{counter}"
localflow undo

# Data entry
localflow data-add -d 2024-12-15 --desc "Lunch" -c "Expense" -a -50000
localflow data-list
localflow data-export backup.json

# Document conversion
localflow convert data.csv excel
localflow office-pdf document.docx

# License management
localflow license
localflow license --activate <key>
```

---

## 🛠️ Admin Setup (For Developers)

### Setting Up Payment System

LocalFlow includes a complete payment processing system for monetizing your app via Ko-fi.

#### 1. Configure Email

**Option A: Outlook (Recommended - No App Password)**

```bash
# Run setup script
.\setup_outlook.bat

# Or manually edit .env
SENDER_EMAIL=your-email@outlook.com
SENDER_PASSWORD=your-regular-password
SMTP_SERVER=smtp-mail.outlook.com
SMTP_PORT=587
```

**Option B: Gmail (Requires App Password)**

1. Enable 2FA on Gmail
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Update `.env`:

```env
SENDER_EMAIL=your-email@gmail.com
SENDER_PASSWORD=your-16-char-app-password
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
```

**Option C: Other Providers**

- **Brevo** (300 emails/day free): smtp-relay.brevo.com:587
- **SendGrid** (100 emails/day free): smtp.sendgrid.net:587
- **Mailgun**: smtp.mailgun.org:587

#### 2. Configure Ko-fi

Update `.env`:
```env
KOFI_USERNAME=your-kofi-username
LICENSE_PRICE=10.0
```

#### 3. Process Payments

When a customer pays on Ko-fi:

```bash
# Run admin tool
python admin_tool.py

# Select option 1 (Process payment email)
# Paste Ko-fi email notification
# Press Enter twice

# Tool will:
# - Extract Machine ID from email
# - Generate license key
# - Send email to customer automatically
# - Save payment record to database
```

#### 4. Admin Tool Features

```bash
python admin_tool.py
```

**Options:**
1. **Process payment email** - Main function for processing Ko-fi payments
2. **Show pending payments** - View unprocessed payments
3. **Show statistics** - Revenue and payment counts
4. **Generate key manually** - For special cases
5. **Exit**

#### 5. Payment Database

All payments stored in `payments.db` (SQLite):
- Transaction history
- License keys
- Customer information
- Payment status

**Backup regularly:**
```bash
copy payments.db payments_backup.db
```

---

## 📚 Documentation

### For Users
- **Getting PRO License** - See License tab in app
- **CLI Reference** - Run `localflow --help`
- **Troubleshooting** - See below

### For Admins/Developers
- **Admin Guide** - `ADMIN_GUIDE.md` - Email setup, payment processing
- **User Guide** - `PRO_LICENSE_GUIDE.md` - Customer-facing instructions
- **Code Summary** - See artifacts for implementation details

---

## 📊 Project Structure

```
localflow/
├── core/                      # Core modules
│   ├── renamer.py            # File renaming logic
│   ├── converter.py          # CSV conversion
│   ├── watcher.py            # Folder monitoring
│   ├── license.py            # License management
│   ├── payment_tracker.py    # Payment database [NEW]
│   ├── email_sender.py       # Email delivery [NEW]
│   ├── config.py             # Configuration [NEW]
│   ├── data_entry.py         # Data entry logic
│   ├── data_store.py         # SQLite storage
│   └── libreoffice_integration.py
├── gui/                       # GUI components
│   ├── app.py                # Main window (with purchase dialog)
│   ├── data_tab.py           # Data entry tab
│   └── libreoffice_tab.py    # LibreOffice tab
├── cli/                       # CLI interface
│   └── main.py               # CLI commands
├── admin_tool.py             # Payment processing tool [NEW]
├── setup_outlook.bat         # Email setup script [NEW]
├── .env.example              # Config template [NEW]
├── ADMIN_GUIDE.md            # Admin documentation [NEW]
├── PRO_LICENSE_GUIDE.md      # User documentation [NEW]
├── main.py                    # Entry point
└── requirements.txt           # Dependencies
```

---

## 🔧 Building from Source

```bash
# Install dependencies
pip install -r requirements.txt

# Build executable
python -m PyInstaller build.spec

# Output: dist/LocalFlow.exe
```

---

## 🐛 Troubleshooting

### For Users

**"Invalid License Key"**
- Ensure you copied the key correctly (no extra spaces)
- Verify you're on the same computer where you got the Machine ID
- Contact support if issue persists

**"License Key Not Received"**
- Check spam/junk folder
- Wait full 24 hours
- Contact support with Ko-fi transaction ID

**LibreOffice Not Found**
```bash
localflow office-info
# Install from: https://www.libreoffice.org/download/
```

### For Admins

**Email Not Sending**
- Check `.env` file has correct credentials
- Verify internet connection
- For Gmail: Use App Password, not regular password
- For Outlook: Regular password works

**Can't Extract Machine ID from Ko-fi Email**
- Customer didn't include Machine ID in message
- Use admin tool option 4 to generate key manually
- Ask customer for their Machine ID

**Payment Database Issues**
- Backup `payments.db` regularly
- Check file permissions
- Verify SQLite is working: `python -c "import sqlite3; print('OK')"`

---

## 💡 Use Cases

### File Organization
```bash
# Rename photos by date
localflow run ./photos "Photo_{date}_{counter}"

# Auto-organize downloads
localflow watch ./downloads "Download_{date}_{time}"
```

### Data Tracking
```bash
# Track expenses
localflow data-add -d 2024-12-15 --desc "Lunch" -c "Expense" -a -50000

# Monthly statistics
localflow data-stats --from 2024-12-01 --to 2024-12-31
```

### Document Processing
```bash
# Convert all Word docs to PDF
localflow office-batch-pdf ./contracts

# Generate Excel reports
localflow convert sales_data.csv excel
```

---

## 🔐 Security & Privacy

- **100% Offline** - No data sent to external servers
- **Local Storage** - All data stored in SQLite locally
- **Machine-Specific Licenses** - Keys tied to specific computers
- **Secure Credentials** - `.env` file gitignored
- **Payment Privacy** - Only admin sees payment details

---

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📝 License

LocalFlow is proprietary software with FREE and PRO tiers.
- **FREE tier**: Personal use with limitations
- **PRO tier**: Commercial use with full features ($10 one-time)

---

## 📞 Support

- **For Users**: See `PRO_LICENSE_GUIDE.md`
- **For Admins**: See `ADMIN_GUIDE.md`
- **Email**: [Your support email]
- **Ko-fi**: ko-fi.com/elghetto

---

## 🎉 What's New

### Version 2.0.0
- ✅ **Ko-fi Payment Integration** - Accept payments via Ko-fi
- ✅ **Automated License Delivery** - Email keys automatically
- ✅ **Payment Tracking System** - SQLite database for transactions
- ✅ **Admin Tool** - CLI for processing payments
- ✅ **Purchase Dialog** - Beautiful in-app purchase flow
- ✅ **Email Templates** - Professional HTML emails
- ✅ **Outlook Support** - No App Password required

### Version 1.0.0
- ✅ Complete data entry module
- ✅ LibreOffice integration
- ✅ 16 CLI commands
- ✅ Professional GUI with 5 tabs
- ✅ Offline licensing system

---

## 🚀 Quick Links

- **Get PRO**: Open LocalFlow → License tab → "Get PRO License"
- **Admin Setup**: See [Admin Setup](#-admin-setup-for-developers)
- **Documentation**: `ADMIN_GUIDE.md` and `PRO_LICENSE_GUIDE.md`
- **Support**: Ko-fi.com/elghetto

---

**LocalFlow** - Automate your workflows, offline. Monetize your app, easily.

Made with ❤️ for Windows users who value privacy and productivity.
