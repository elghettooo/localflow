# Setup Outlook Email Configuration
# Run this script to configure your Outlook email for LocalFlow

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "LocalFlow - Outlook Email Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Get password securely
$password = Read-Host "Enter password for gemmusoc@outlook.com" -AsSecureString
$BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($password)
$plainPassword = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)

# Create .env file content
$envContent = "# LocalFlow Configuration`n"
$envContent += "# Email settings for license key delivery`n`n"
$envContent += "# Email Configuration (Outlook)`n"
$envContent += "SENDER_EMAIL=gemmusoc@outlook.com`n"
$envContent += "SENDER_PASSWORD=$plainPassword`n"
$envContent += "SMTP_SERVER=smtp-mail.outlook.com`n"
$envContent += "SMTP_PORT=587`n`n"
$envContent += "# Ko-fi Settings`n"
$envContent += "KOFI_USERNAME=elghetto`n"
$envContent += "LICENSE_PRICE=10.0`n"

# Save to .env
$envContent | Set-Content .env -NoNewline

Write-Host ""
Write-Host "✓ Email configuration saved!" -ForegroundColor Green
Write-Host ""
Write-Host "Configuration:" -ForegroundColor Yellow
Write-Host "  Email: gemmusoc@outlook.com" -ForegroundColor White
Write-Host "  SMTP: smtp-mail.outlook.com:587" -ForegroundColor White
Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Setup Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host "1. Run: python admin_tool.py" -ForegroundColor White
Write-Host "2. Test with option 3 (Show statistics)" -ForegroundColor White
Write-Host ""
