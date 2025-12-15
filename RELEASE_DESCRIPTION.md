# LocalFlow v2.0.0 - Desktop Automation Suite

Professional Windows desktop automation with file operations, data management, and document conversion.

## ✨ Features

### 🗂️ File Management
- **Batch file rename** with pattern support ({name}, {counter}, {date}, {time})
- **Folder watcher** for auto-renaming new files
- **Undo support** for safe operations
- Pattern preview before applying changes

### 📊 Data Entry & Tracking
- **Offline data entry** for income and expenses
- **SQLite storage** - fast and reliable
- **CSV/JSON import/export** for backups
- **Statistics and reporting** by category and date range
- Track unlimited transactions (PRO)

### 📄 Document Conversion
- **CSV to Excel/PDF** conversion
- **LibreOffice integration** for document conversion (.doc, .docx, .odt to PDF)
- **Batch processing** support
- Professional formatting

### 💰 PRO License System
- **Ko-fi payment integration** - easy payments
- **Automated license delivery** via email
- **Machine-specific licensing** for security
- **Admin tools** for payment processing
- **Offline licensing** - no internet required after activation

## 💎 License Tiers

### FREE Tier
- ✅ Rename up to 50 files
- ✅ CSV up to 100 rows
- ✅ PDF with watermark
- ✅ Data entry: 50 entries
- ✅ LibreOffice integration
- ✅ All core features available

### PRO Tier ($10 one-time payment)
- ✅ **Unlimited file rename**
- ✅ **Unlimited CSV rows**
- ✅ **No watermarks**
- ✅ **Unlimited data entries**
- ✅ **Priority support**
- ✅ **Lifetime license**
- ✅ **All future updates**

## 📥 Installation

### Quick Start (3 Steps)

1. **Download** `LocalFlow_v2.0.0.zip` below
2. **Extract** the ZIP file to any folder
3. **Run** `LocalFlow.exe`

**No Python installation required!** Everything is bundled.

### What's Included

After extraction, you'll have:
- `LocalFlow.exe` - Main application (83 MB)
- `README.md` - Full documentation
- `ADMIN_GUIDE.md` - For developers/admins
- `PRO_LICENSE_GUIDE.md` - How to get PRO license

### System Requirements

- **OS:** Windows 10 or later (64-bit)
- **RAM:** 4 GB minimum
- **Disk:** 100 MB free space
- **Optional:** LibreOffice for document conversion

## 🚀 Quick Start Guide

### First Launch

1. Double-click `LocalFlow.exe`
2. Choose your mode:
   - **GUI Mode** - User-friendly interface with tabs
   - **CLI Mode** - Command-line for automation

### GUI Mode

The GUI has 5 tabs:

1. **Batch Rename** - Preview and apply file renames
2. **CSV Converter** - Convert CSV to Excel/PDF
3. **📊 Data** - Data entry and management
4. **📄 LibreOffice** - Document conversion
5. **License** - View status or get PRO

### CLI Mode

```bash
# File renaming
LocalFlow.exe preview ./files "{name}_{counter}"
LocalFlow.exe run ./files "{name}_{counter}"

# Data entry
LocalFlow.exe data-add -d 2024-12-15 --desc "Lunch" -c "Expense" -a -50000

# Document conversion
LocalFlow.exe convert data.csv excel
LocalFlow.exe office-pdf document.docx
```

## 💎 Getting PRO License

### For Users

1. **Open LocalFlow** → Go to **License** tab
2. **Copy your Machine ID** (shown in the app)
3. **Donate $10 on Ko-fi:** https://ko-fi.com/elghetto
4. **Include your Machine ID** in the donation message
5. **Receive license key** via email (within 24 hours)
6. **Activate** in LocalFlow License tab

### Support

- **Ko-fi:** https://ko-fi.com/elghetto
- **GitHub Issues:** https://github.com/elghettooo/localflow/issues
- **Documentation:** See README.md in the download

## 🔗 Links

- **Repository:** https://github.com/elghettooo/localflow
- **Documentation:** [README.md](https://github.com/elghettooo/localflow/blob/main/README.md)
- **Get PRO License:** https://ko-fi.com/elghetto
- **Report Issues:** https://github.com/elghettooo/localflow/issues

## 🆕 What's New in v2.0.0

### Payment & Licensing
- ✅ **Ko-fi payment integration** - Accept payments easily
- ✅ **Automated license delivery** - Email keys automatically
- ✅ **Payment tracking system** - SQLite database for transactions
- ✅ **Admin tool** - CLI for processing payments
- ✅ **Purchase dialog** - Beautiful in-app purchase flow
- ✅ **Email templates** - Professional HTML emails
- ✅ **Outlook support** - No App Password required

### Core Features
- ✅ Complete data entry module with statistics
- ✅ LibreOffice integration for document conversion
- ✅ 16 CLI commands for automation
- ✅ Professional GUI with 5 tabs
- ✅ Offline licensing system
- ✅ Undo support for file operations

## 🔐 Security & Privacy

- **100% Offline** - No data sent to external servers
- **Local Storage** - All data stored in SQLite locally
- **Machine-Specific Licenses** - Keys tied to specific computers
- **No Tracking** - Zero analytics or telemetry
- **Open Source** - Code available on GitHub

## 💡 Use Cases

### File Organization
- Rename photos by date: `Photo_{date}_{counter}`
- Organize downloads automatically
- Batch rename documents with patterns

### Data Tracking
- Track daily expenses and income
- Generate monthly reports
- Export to CSV for analysis

### Document Processing
- Convert CSV reports to Excel
- Batch convert Word docs to PDF
- Professional formatting for presentations

## 🐛 Troubleshooting

### "Windows protected your PC" message
This is normal for new apps. Click "More info" → "Run anyway"

### LibreOffice not found
1. Download from: https://www.libreoffice.org/download/
2. Install LibreOffice
3. Restart LocalFlow

### License key not working
- Ensure you copied the key correctly (no extra spaces)
- Verify you're on the same computer where you got the Machine ID
- Contact support if issue persists

## 📞 Support

### For Users
- **Ko-fi:** https://ko-fi.com/elghetto
- **GitHub Issues:** https://github.com/elghettooo/localflow/issues
- **Documentation:** See `PRO_LICENSE_GUIDE.md` in the download

### For Developers
- **Source Code:** https://github.com/elghettooo/localflow
- **Admin Guide:** See `ADMIN_GUIDE.md` in the download
- **Contributing:** Pull requests welcome!

## 📝 License

LocalFlow is proprietary software with FREE and PRO tiers.
- **FREE tier:** Personal use with limitations
- **PRO tier:** Commercial use with full features ($10 one-time)

See [LICENSE](https://github.com/elghettooo/localflow/blob/main/LICENSE) for details.

---

**LocalFlow** - Automate your workflows, offline. Monetize your app, easily.

Made with ❤️ for Windows users who value privacy and productivity.

**Download now and start automating!** 🚀
