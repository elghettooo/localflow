# Build script for LocalFlow
# Creates Windows executable using PyInstaller

Write-Host "Building LocalFlow..." -ForegroundColor Cyan

# Check if PyInstaller is installed
try {
    python -m PyInstaller --version | Out-Null
} catch {
    Write-Host "PyInstaller not found. Installing..." -ForegroundColor Yellow
    pip install pyinstaller
}

# Clean previous builds
if (Test-Path "dist") {
    Remove-Item -Recurse -Force "dist"
}
if (Test-Path "build") {
    Remove-Item -Recurse -Force "build"
}

# Build executable
Write-Host "Running PyInstaller..." -ForegroundColor Cyan
python -m PyInstaller build.spec

if ($LASTEXITCODE -eq 0) {
    Write-Host "`nBuild successful!" -ForegroundColor Green
    Write-Host "Executable location: dist\LocalFlow.exe" -ForegroundColor Green
    
    # Show file size
    $fileSize = (Get-Item "dist\LocalFlow.exe").Length / 1MB
    Write-Host ("File size: {0:N2} MB" -f $fileSize) -ForegroundColor Cyan
} else {
    Write-Host "`nBuild failed!" -ForegroundColor Red
    exit 1
}
