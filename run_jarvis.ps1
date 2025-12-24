# Check for Python
try {
    $null = python --version
} catch {
    Write-Host "Python not found in PATH. Please install Python 3.10+ from python.org" -ForegroundColor Red
    Write-Host "Make sure to check 'Add Python to PATH' during installation."
    $host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
    exit
}

# Create Venv
if (-not (Test-Path "venv")) {
    Write-Host "Creating virtual environment..."
    python -m venv venv
}

# Activate and Install
Write-Host "Activating environment and installing dependencies..."
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Run
Write-Host "Starting Jarvis..."
python main.py
