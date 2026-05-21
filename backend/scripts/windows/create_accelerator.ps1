# create_accelerator.ps1
$API_URL = "http://localhost:8000/api/v1"
$EMAIL = "superadmin@gmail.com"
$PASSWORD = "Qwerty123"
$UNIVERSITY_SLUG = "ru-moscow-guu"

function Write-ColorOutput {
    param([string]$ForegroundColor, [string]$Message)
    Write-Host $Message -ForegroundColor $ForegroundColor
}

# Login
$loginBody = @{
    username = $EMAIL
    password = $PASSWORD
}
$loginResponse = Invoke-RestMethod -Uri "$API_URL/auth/login" -Method Post -Body $loginBody -ContentType "application/x-www-form-urlencoded"
$TOKEN = $loginResponse.access_token
$headers = @{ Authorization = "Bearer $TOKEN" }

# Create accelerator
$body = @{
    name = "Startup Accelerator 2026"
    description = "University startup accelerator program for innovative projects."
    is_active = $true
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "$API_URL/university/$UNIVERSITY_SLUG/accelerator/" -Method Post -Headers $headers -Body $body -ContentType "application/json"
    $accelSlug = $response.slug
    Write-ColorOutput Green "Accelerator created: $accelSlug"
} catch {
    Write-ColorOutput Red "Error creating accelerator"
    Write-Host $_.Exception.Message
}