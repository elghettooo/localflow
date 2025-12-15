# LocalFlow - GitHub Setup Script
# Configured for: https://github.com/elghettooo

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "LocalFlow - GitHub Publishing Setup" -ForegroundColor Cyan
Write-Host "GitHub: https://github.com/elghettooo" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Check if build exists
if (-not (Test-Path "dist\LocalFlow.exe")) {
    Write-Host "ERROR: LocalFlow.exe not found in dist folder!" -ForegroundColor Red
    Write-Host "Please wait for build to complete..." -ForegroundColor Yellow
    exit
}

$fileSize = (Get-Item "dist\LocalFlow.exe").Length / 1MB
Write-Host "✓ LocalFlow.exe found! ($([math]::Round($fileSize, 2)) MB)" -ForegroundColor Green
Write-Host ""

# Create release package
Write-Host "Creating release package..." -ForegroundColor Yellow
New-Item -ItemType Directory -Path "LocalFlow_v2.0.0" -Force | Out-Null
Copy-Item "dist\LocalFlow.exe" "LocalFlow_v2.0.0\"
Copy-Item "README.md" "LocalFlow_v2.0.0\"
Copy-Item "PRO_LICENSE_GUIDE.md" "LocalFlow_v2.0.0\"
Copy-Item "ADMIN_GUIDE.md" "LocalFlow_v2.0.0\"

Write-Host "✓ Files copied to LocalFlow_v2.0.0\" -ForegroundColor Green
Write-Host ""

# Create ZIP
Write-Host "Creating ZIP file..." -ForegroundColor Yellow
if (Test-Path "LocalFlow_v2.0.0.zip") {
    Remove-Item "LocalFlow_v2.0.0.zip"
}
Compress-Archive -Path "LocalFlow_v2.0.0" -DestinationPath "LocalFlow_v2.0.0.zip"

$zipSize = (Get-Item "LocalFlow_v2.0.0.zip").Length / 1MB
Write-Host "✓ LocalFlow_v2.0.0.zip created! ($([math]::Round($zipSize, 2)) MB)" -ForegroundColor Green
Write-Host ""

# Git setup
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "Git Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

$gitExists = Test-Path ".git"

if (-not $gitExists) {
    Write-Host "Initializing Git repository..." -ForegroundColor Yellow
    git init
    git add .
    git commit -m "Initial release v2.0.0 - Ko-fi payment integration"
    Write-Host "✓ Git initialized and committed" -ForegroundColor Green
}
else {
    Write-Host "✓ Git already initialized" -ForegroundColor Green
    Write-Host ""
    Write-Host "Adding all files..." -ForegroundColor Yellow
    git add .
    git commit -m "Release v2.0.0 - Ko-fi payment integration"
    Write-Host "✓ Files committed" -ForegroundColor Green
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "NEXT STEPS - Copy & Paste These Commands:" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "1. CREATE GITHUB REPOSITORY:" -ForegroundColor Yellow
Write-Host "   Go to: https://github.com/new" -ForegroundColor White
Write-Host "   - Name: localflow" -ForegroundColor White
Write-Host "   - Description: Desktop Automation Suite for Windows with Ko-fi integration" -ForegroundColor White
Write-Host "   - Public" -ForegroundColor White
Write-Host "   - DON'T initialize with README" -ForegroundColor White
Write-Host "   - Click 'Create repository'" -ForegroundColor White
Write-Host ""

Write-Host "2. PUSH CODE (Copy these commands):" -ForegroundColor Yellow
Write-Host ""
Write-Host "git remote add origin https://github.com/elghettooo/localflow.git" -ForegroundColor Green
Write-Host "git branch -M main" -ForegroundColor Green
Write-Host "git push -u origin main" -ForegroundColor Green
Write-Host ""

Write-Host "3. CREATE RELEASE:" -ForegroundColor Yellow
Write-Host "   Go to: https://github.com/elghettooo/localflow/releases/new" -ForegroundColor White
Write-Host "   - Tag: v2.0.0" -ForegroundColor White
Write-Host "   - Title: LocalFlow v2.0.0 - Desktop Automation Suite" -ForegroundColor White
Write-Host "   - Upload: LocalFlow_v2.0.0.zip" -ForegroundColor White
Write-Host "   - Click 'Publish release'" -ForegroundColor White
Write-Host ""

Write-Host "4. GET DOWNLOAD LINK:" -ForegroundColor Yellow
Write-Host "   After publishing, your download link will be:" -ForegroundColor White
Write-Host "   https://github.com/elghettooo/localflow/releases/download/v2.0.0/LocalFlow_v2.0.0.zip" -ForegroundColor Green
Write-Host ""

Write-Host "5. POST ON FACEBOOK:" -ForegroundColor Yellow
Write-Host "   - Open: FACEBOOK_POSTS.md" -ForegroundColor White
Write-Host "   - Copy first post" -ForegroundColor White
Write-Host "   - Replace [YOUR GITHUB LINK] with:" -ForegroundColor White
Write-Host "     https://github.com/elghettooo/localflow/releases" -ForegroundColor Green
Write-Host ""

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "✓ Release package ready: LocalFlow_v2.0.0.zip" -ForegroundColor Green
Write-Host "✓ Git repository ready to push" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press any key to open GitHub in browser..." -ForegroundColor Yellow
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
Start-Process "https://github.com/new"
