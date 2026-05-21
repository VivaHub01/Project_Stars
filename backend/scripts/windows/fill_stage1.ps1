# fill_stage1.ps1
$API_URL = "http://localhost:8000/api/v1"
$LEADER_EMAIL = "leader@gmail.com"
$LEADER_PASSWORD = "Qwerty123"

function Write-ColorOutput {
    param([string]$ForegroundColor, [string]$Message)
    Write-Host $Message -ForegroundColor $ForegroundColor
}

Write-ColorOutput Cyan "=== Заполнение первого этапа ==="

# Логин leader
Write-Host "Логин leader..."
$body = "username=$LEADER_EMAIL&password=$LEADER_PASSWORD"
$loginResponse = Invoke-RestMethod -Uri "$API_URL/auth/login" -Method Post -Body $body -ContentType "application/x-www-form-urlencoded"
$TOKEN = $loginResponse.access_token
$headers = @{ Authorization = "Bearer $TOKEN" }

# Получаем проекты leader
Write-Host "Получение проектов..."
$projects = Invoke-RestMethod -Uri "$API_URL/projects/" -Headers $headers
$PROJECT_ID = $projects[0].id

if (-not $PROJECT_ID) {
    Write-ColorOutput Red "Проекты не найдены. Сначала запустите submit_and_approve_application.ps1"
    exit 1
}
Write-Host "Проект ID: $PROJECT_ID"

# Получаем детали проекта
Write-Host "Получение деталей проекта..."
$project = Invoke-RestMethod -Uri "$API_URL/projects/$PROJECT_ID" -Headers $headers

# Отправляем ответы на первый этап
Write-Host "Отправка ответов на этап 1..."
$submitBody = @{
    answers = @(
        @{
            question_id = 1
            value = "Our project solves the problem of inefficient team collaboration in remote work environments. Teams struggle with task management, communication, and tracking progress across different time zones."
        },
        @{
            question_id = 2
            value = "Our target audience includes remote teams, freelance collectives, startups with distributed workforce, and companies transitioning to hybrid work models. Estimated market size is 50M+ knowledge workers globally."
        },
        @{
            question_id = 3
            value = "Our unique value proposition is an AI-powered assistant that automatically prioritizes tasks, schedules meetings based on team availability, and provides real-time productivity insights. Unlike competitors, we integrate with 50+ tools and use ML to predict project bottlenecks."
        },
        @{
            question_id = 4
            value = "AI/ML"
        }
    )
} | ConvertTo-Json -Depth 10

try {
    $submitResponse = Invoke-RestMethod -Uri "$API_URL/projects/$PROJECT_ID/submit-stage" -Method Post -Headers $headers -Body $submitBody -ContentType "application/json"
    if ($submitResponse.message) {
        Write-ColorOutput Green "Этап 1 успешно заполнен!"
        Write-Host "Ответ: $($submitResponse | ConvertTo-Json)"
    }
} catch {
    Write-ColorOutput Red "Ошибка заполнения этапа"
    Write-Host "Ответ: $($_.Exception.Message)"
}

Write-Host ""
Write-ColorOutput Cyan "=== Готово ==="