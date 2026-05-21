# create_application_form.ps1
$API_URL = "http://localhost:8000/api/v1"
$EMAIL = "superadmin@gmail.com"
$PASSWORD = "Qwerty123"
$UNIVERSITY_SLUG = "ru-moscow-guu"
$ACCELERATOR_SLUG = "startup-accelerator-2026"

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

$QUESTION_URL = "$API_URL/university/$UNIVERSITY_SLUG/accelerator/$ACCELERATOR_SLUG/application-form/questions"

# Create questions
$questions = @(
    @{
        text = "Team Name"
        description = "Enter the name of your team"
        question_type = "text"
        is_required = $true
        order = 1
    },
    @{
        text = "Project Description"
        description = "Describe your project idea in detail"
        question_type = "textarea"
        is_required = $true
        order = 2
    },
    @{
        text = "Team Size"
        description = "How many people are in your team?"
        question_type = "integer"
        is_required = $true
        order = 3
    },
    @{
        text = "Project Stage"
        description = "What stage is your project currently at?"
        question_type = "select"
        is_required = $true
        order = 4
        options = @("Idea", "MVP", "Beta", "Launched")
    },
    @{
        text = "Project Link"
        description = "Link to your project website or presentation"
        question_type = "url"
        is_required = $false
        order = 5
    }
)

foreach ($q in $questions) {
    $body = $q | ConvertTo-Json
    Invoke-RestMethod -Uri $QUESTION_URL -Method Post -Headers $headers -Body $body -ContentType "application/json" | Out-Null
}

Write-ColorOutput Green "Application form created (5 questions)"