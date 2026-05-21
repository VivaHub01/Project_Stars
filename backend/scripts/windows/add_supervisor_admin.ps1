# add_supervisor_admin.ps1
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

# Add supervisor
try {
    $response = Invoke-RestMethod -Uri "$API_URL/university/$UNIVERSITY_SLUG/supervisors/supervisor@gmail.com?university=State%20University%20of%20Management&region=ru" -Method Post -Headers $headers -ContentType "application/json"
    if ($response.message) {
        Write-ColorOutput Green "Supervisor added"
    }
} catch {
    Write-ColorOutput Red "Error adding supervisor"
}

# Add admin
try {
    $response = Invoke-RestMethod -Uri "$API_URL/university/$UNIVERSITY_SLUG/admins/admin@gmail.com" -Method Post -Headers $headers -ContentType "application/json"
    if ($response.message) {
        Write-ColorOutput Green "Admin added"
    }
} catch {
    Write-ColorOutput Red "Error adding admin"
}