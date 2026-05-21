# create_test_users.ps1
$API_URL = "http://localhost:8000/api/v1"
$PASSWORD = "Qwerty123"

function Write-ColorOutput {
    param([string]$ForegroundColor, [string]$Message)
    Write-Host $Message -ForegroundColor $ForegroundColor
}

function Register-User {
    param([string]$Email, [string]$Role)
    
    try {
        $body = @{
            email = $Email
            password = $PASSWORD
            role = $Role
        } | ConvertTo-Json
        
        $response = Invoke-RestMethod -Uri "$API_URL/auth/register" -Method Post -Body $body -ContentType "application/json" -ErrorAction Stop
        Write-ColorOutput Green "  OK $Email created"
        return $response
    } catch {
        if ($_.Exception.Message -like "*already registered*" -or $_.Exception.Message -like "*409*") {
            Write-ColorOutput Yellow "  WARNING $Email already exists"
        } else {
            Write-ColorOutput Red "  ERROR creating $Email : $_"
        }
        return $null
    }
}

# Register superadmin
Register-User -Email "superadmin@gmail.com" -Role "superadmin"

# Login superadmin
$loginBody = @{
    username = "superadmin@gmail.com"
    password = $PASSWORD
}
$loginResponse = Invoke-RestMethod -Uri "$API_URL/auth/login" -Method Post -Body $loginBody -ContentType "application/x-www-form-urlencoded"
$TOKEN = $loginResponse.access_token
$headers = @{ Authorization = "Bearer $TOKEN" }

# Get superadmin ID
$meResponse = Invoke-RestMethod -Uri "$API_URL/users/me" -Headers $headers
$ADMIN_ID = $meResponse.id

# Activate superadmin
$updateBody = @{
    disabled = $false
    role = "superadmin"
} | ConvertTo-Json
Invoke-RestMethod -Uri "$API_URL/users/$ADMIN_ID" -Method Put -Headers $headers -Body $updateBody -ContentType "application/json" | Out-Null
Write-ColorOutput Green "  OK superadmin activated"

# Register other users
Register-User -Email "admin@gmail.com" -Role "user"
Register-User -Email "supervisor@gmail.com" -Role "user"
Register-User -Email "leader@gmail.com" -Role "user"
Register-User -Email "member-one@gmail.com" -Role "user"
Register-User -Email "member-two@gmail.com" -Role "user"
Register-User -Email "member-three@gmail.com" -Role "user"

# Activate all users
$usersList = Invoke-RestMethod -Uri "$API_URL/users/?skip=0&limit=100" -Headers $headers

foreach ($user in $usersList) {
    if ($user.disabled -eq $true) {
        $activateBody = @{ disabled = $false } | ConvertTo-Json
        Invoke-RestMethod -Uri "$API_URL/users/$($user.id)" -Method Put -Headers $headers -Body $activateBody -ContentType "application/json" | Out-Null
    }
}

Write-ColorOutput Green "All users activated"