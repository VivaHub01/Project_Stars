# setup_all.ps1
$SCRIPT_DIR = Split-Path -Parent $MyInvocation.MyCommand.Path
$API_URL = "http://localhost:8000/api/v1"

function Write-ColorOutput {
    param([string]$ForegroundColor, [string]$Message)
    Write-Host $Message -ForegroundColor $ForegroundColor
}

Clear-Host
Write-ColorOutput Cyan "============================================"
Write-ColorOutput Cyan "   ProjectStars - Full System Setup   "
Write-ColorOutput Cyan "============================================"
Write-Host ""

Write-ColorOutput Yellow "[1/7] Checking API..."
try {
    $health = Invoke-RestMethod -Uri "$API_URL/dev/health" -Method Get -ErrorAction Stop
    if ($health -match "DEV") {
        Write-ColorOutput Green "  API available"
    }
} catch {
    Write-ColorOutput Red "  API not available. Run: docker-compose up -d"
    exit 1
}

Write-ColorOutput Yellow "[2/7] Creating users..."
& "$SCRIPT_DIR\create_test_users.ps1"

Write-ColorOutput Yellow "[3/7] Creating university..."
& "$SCRIPT_DIR\create_university.ps1"

Write-ColorOutput Yellow "[4/7] Creating accelerator..."
& "$SCRIPT_DIR\create_accelerator.ps1"

Write-ColorOutput Yellow "[5/7] Adding supervisor and admin..."
& "$SCRIPT_DIR\add_supervisor_admin.ps1"

Write-ColorOutput Yellow "[6/7] Creating application form..."
& "$SCRIPT_DIR\create_application_form.ps1"

Write-ColorOutput Yellow "[7/7] Creating stages..."
& "$SCRIPT_DIR\create_stages.ps1"

Write-Host ""
Write-ColorOutput Cyan "============================================"
Write-ColorOutput Cyan "           Setup Complete!              "
Write-ColorOutput Cyan "============================================"
Write-Host ""
Write-Host "Users:"
Write-ColorOutput Green "  superadmin@gmail.com / Qwerty123 (superadmin)"
Write-ColorOutput Green "  leader@gmail.com     / Qwerty123 (user)"
Write-ColorOutput Green "  member-one@gmail.com / Qwerty123 (user)"
Write-ColorOutput Green "  member-two@gmail.com / Qwerty123 (user)"
Write-ColorOutput Green "  member-three@gmail.com / Qwerty123 (user)"
Write-Host ""
Write-ColorOutput Green "University: ru-moscow-guu"
Write-ColorOutput Green "Accelerator: startup-accelerator-2026"
Write-Host ""
Write-ColorOutput Cyan "Submit application: .\submit_and_approve_application.ps1"