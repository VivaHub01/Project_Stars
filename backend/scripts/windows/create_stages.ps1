# create_stages.ps1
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

$STAGE_URL = "$API_URL/university/$UNIVERSITY_SLUG/accelerator/$ACCELERATOR_SLUG/stages"

# Stage 1: Idea & Concept
Write-Host "Creating stage 1..."
$stage1 = @{
    name = "Idea & Concept"
    description = "Define your project idea, target audience and value proposition"
    order = 1
    requires_supervisor_review = $true
    is_active = $true
    questions = @(
        @{
            text = "What problem does your project solve?"
            description = "Describe the main problem your target audience faces"
            question_type = "textarea"
            is_required = $true
            order = 1
        },
        @{
            text = "Who is your target audience?"
            description = "Describe your ideal users or customers"
            question_type = "textarea"
            is_required = $true
            order = 2
        },
        @{
            text = "What is your unique value proposition?"
            description = "What makes your solution different from competitors?"
            question_type = "textarea"
            is_required = $true
            order = 3
        },
        @{
            text = "Project category"
            description = "Select the category that best fits your project"
            question_type = "select"
            is_required = $true
            order = 4
            options = @("EdTech", "FinTech", "HealthTech", "GreenTech", "AI/ML", "E-commerce", "Other")
        }
    )
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-RestMethod -Uri $STAGE_URL -Method Post -Headers $headers -Body $stage1 -ContentType "application/json"
    if ($response.id) {
        Write-ColorOutput Green "  OK Stage 1 created with 4 questions"
    }
} catch {
    Write-ColorOutput Red "  ERROR creating stage 1"
}

# Stage 2: MVP & Prototype
Write-Host "Creating stage 2..."
$stage2 = @{
    name = "MVP & Prototype"
    description = "Develop a minimum viable product and present your prototype"
    order = 2
    requires_supervisor_review = $true
    is_active = $true
    questions = @(
        @{
            text = "Describe your MVP features"
            description = "List the core features of your minimum viable product"
            question_type = "textarea"
            is_required = $true
            order = 1
        },
        @{
            text = "Technology stack"
            description = "What technologies are you using to build your product?"
            question_type = "text"
            is_required = $true
            order = 2
        },
        @{
            text = "Prototype or demo link"
            description = "Provide a link to your prototype or demo video"
            question_type = "url"
            is_required = $false
            order = 3
        },
        @{
            text = "Did you conduct user testing?"
            description = "Have you tested your MVP with real users?"
            question_type = "boolean"
            is_required = $true
            order = 4
        }
    )
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-RestMethod -Uri $STAGE_URL -Method Post -Headers $headers -Body $stage2 -ContentType "application/json"
    if ($response.id) {
        Write-ColorOutput Green "  OK Stage 2 created with 4 questions"
    }
} catch {
    Write-ColorOutput Red "  ERROR creating stage 2"
}

# Stage 3: Business Model
Write-Host "Creating stage 3..."
$stage3 = @{
    name = "Business Model"
    description = "Define your business model, monetization strategy and financial projections"
    order = 3
    requires_supervisor_review = $true
    is_active = $true
    questions = @(
        @{
            text = "Revenue model"
            description = "How will your project generate revenue?"
            question_type = "select"
            is_required = $true
            order = 1
            options = @("Subscription", "Freemium", "Advertising", "Transaction fees", "Licensing", "Other")
        },
        @{
            text = "Target market size"
            description = "Estimated number of potential users/customers"
            question_type = "integer"
            is_required = $true
            order = 2
        },
        @{
            text = "Financial projections for year 1"
            description = "Describe your expected revenue and expenses for the first year"
            question_type = "textarea"
            is_required = $true
            order = 3
        }
    )
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-RestMethod -Uri $STAGE_URL -Method Post -Headers $headers -Body $stage3 -ContentType "application/json"
    if ($response.id) {
        Write-ColorOutput Green "  OK Stage 3 created with 3 questions"
    }
} catch {
    Write-ColorOutput Red "  ERROR creating stage 3"
}

# Stage 4: Final Presentation
Write-Host "Creating stage 4..."
$stage4 = @{
    name = "Final Presentation"
    description = "Prepare and deliver your final pitch presentation"
    order = 4
    requires_supervisor_review = $true
    is_active = $true
    questions = @(
        @{
            text = "Presentation link"
            description = "Link to your pitch deck or presentation"
            question_type = "url"
            is_required = $true
            order = 1
        },
        @{
            text = "Key achievements"
            description = "List your key achievements during the accelerator program"
            question_type = "textarea"
            is_required = $true
            order = 2
        },
        @{
            text = "Next steps after accelerator"
            description = "What are your plans after completing the program?"
            question_type = "textarea"
            is_required = $true
            order = 3
        }
    )
} | ConvertTo-Json -Depth 10

try {
    $response = Invoke-RestMethod -Uri $STAGE_URL -Method Post -Headers $headers -Body $stage4 -ContentType "application/json"
    if ($response.id) {
        Write-ColorOutput Green "  OK Stage 4 created with 3 questions"
    }
} catch {
    Write-ColorOutput Red "  ERROR creating stage 4"
}

Write-ColorOutput Green "Stages and questions created (4 stages, 14 questions)"