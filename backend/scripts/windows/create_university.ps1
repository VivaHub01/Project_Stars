# create_university.ps1
$API_URL = "http://localhost:8000/api/v1"
$EMAIL = "superadmin@gmail.com"
$PASSWORD = "Qwerty123"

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

# Create university
$body = @{
    name = "State University of Management"
    abbreviation = "guu"
    region = "ru"
    city = "moscow"
    description = "The State University of Management is a leading Russian university in the field of management education."
    website = "https://guu.ru"
    location = "Moscow, Ryazansky Prospekt, 99"
    is_active = $true
} | ConvertTo-Json

try {
    $response = Invoke-RestMethod -Uri "$API_URL/university/" -Method Post -Headers $headers -Body $body -ContentType "application/json"
    $slug = $response.slug
    Write-ColorOutput Green "University created: $slug"
} catch {
    Write-ColorOutput Red "Error creating university"
    Write-Host $_.Exception.Message
}