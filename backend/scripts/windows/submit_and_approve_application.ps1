# submit_and_approve_application.ps1
$API_URL = "http://localhost:8000/api/v1"
$UNIVERSITY_SLUG = "ru-moscow-guu"
$ACCELERATOR_SLUG = "startup-accelerator-2026"
$LEADER_EMAIL = "leader@gmail.com"
$LEADER_PASSWORD = "Qwerty123"
$SUPERVISOR_EMAIL = "supervisor@gmail.com"
$SUPERVISOR_PASSWORD = "Qwerty123"

function Write-ColorOutput {
    param([string]$ForegroundColor, [string]$Message)
    Write-Host $Message -ForegroundColor $ForegroundColor
}

# Login leader
$loginBody = @{
    username = $LEADER_EMAIL
    password = $LEADER_PASSWORD
}
$leaderLogin = Invoke-RestMethod -Uri "$API_URL/auth/login" -Method Post -Body $loginBody -ContentType "application/x-www-form-urlencoded"
$LEADER_TOKEN = $leaderLogin.access_token
$leaderHeaders = @{ Authorization = "Bearer $LEADER_TOKEN" }

# Get supervisor ID
$supervisors = Invoke-RestMethod -Uri "$API_URL/university/$UNIVERSITY_SLUG/supervisors" -Headers $leaderHeaders
$SUPERVISOR_ID = $supervisors[0].user_id

# Submit application
$APPLY_URL = "$API_URL/university/$UNIVERSITY_SLUG/accelerator/$ACCELERATOR_SLUG/apply"
$applyBody = @{
    supervisor_id = $SUPERVISOR_ID
    answers = @(
        @{ question_id = 1; value = "Star Warriors" }
        @{ question_id = 2; value = "AI project management platform" }
        @{ question_id = 3; value = "5" }
        @{ question_id = 4; value = "MVP" }
        @{ question_id = 5; value = "https://github.com/starwarriors" }
    )
} | ConvertTo-Json -Depth 10

$applicationResponse = Invoke-RestMethod -Uri $APPLY_URL -Method Post -Headers $leaderHeaders -Body $applyBody -ContentType "application/json"
$APPLICATION_ID = $applicationResponse.id
Write-ColorOutput Green "Application submitted (ID: $APPLICATION_ID)"

# Login supervisor
$loginBody = @{
    username = $SUPERVISOR_EMAIL
    password = $SUPERVISOR_PASSWORD
}
$supervisorLogin = Invoke-RestMethod -Uri "$API_URL/auth/login" -Method Post -Body $loginBody -ContentType "application/x-www-form-urlencoded"
$SUPERVISOR_TOKEN = $supervisorLogin.access_token
$supervisorHeaders = @{ Authorization = "Bearer $SUPERVISOR_TOKEN" }

# Approve application
$REVIEW_URL = "$API_URL/university/$UNIVERSITY_SLUG/accelerator/$ACCELERATOR_SLUG/applications/$APPLICATION_ID/review"
$reviewBody = @{
    status = "approved"
    comment = "Great project! Approved."
} | ConvertTo-Json

try {
    $reviewResponse = Invoke-RestMethod -Uri $REVIEW_URL -Method Post -Headers $supervisorHeaders -Body $reviewBody -ContentType "application/json"
    if ($reviewResponse.message) {
        Write-ColorOutput Green "Application approved!"
        
        # Check project
        $leaderProjects = Invoke-RestMethod -Uri "$API_URL/projects/" -Headers $leaderHeaders
        $projectId = $leaderProjects[0].id
        $projectName = $leaderProjects[0].name
        Write-ColorOutput Green "Project created: $projectName (ID: $projectId)"
    }
} catch {
    Write-ColorOutput Red "Error approving application"
}