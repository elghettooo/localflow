@echo off
echo ============================================================
echo LocalFlow - Outlook Email Setup
echo ============================================================
echo.
echo This will configure your Outlook email for LocalFlow
echo Email: gemmusoc@outlook.com
echo.
set /p password="Enter your Outlook password: "

echo # LocalFlow Configuration> .env
echo # Email settings for license key delivery>> .env
echo.>> .env
echo # Email Configuration (Outlook)>> .env
echo SENDER_EMAIL=gemmusoc@outlook.com>> .env
echo SENDER_PASSWORD=%password%>> .env
echo SMTP_SERVER=smtp-mail.outlook.com>> .env
echo SMTP_PORT=587>> .env
echo.>> .env
echo # Ko-fi Settings>> .env
echo KOFI_USERNAME=elghetto>> .env
echo LICENSE_PRICE=10.0>> .env

echo.
echo ✓ Email configuration saved!
echo.
echo ============================================================
echo Setup Complete!
echo ============================================================
echo.
echo Next steps:
echo 1. Run: python admin_tool.py
echo 2. Test with option 3 (Show statistics)
echo.
pause
