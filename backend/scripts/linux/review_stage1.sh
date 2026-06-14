#!/bin/bash

API_URL="http://localhost:8000/api/v1"
SUPERVISOR_EMAIL="supervisor@gmail.com"
SUPERVISOR_PASSWORD="Qwerty123"
PROJECT_ID=$1

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}Укажите ID проекта: ./review_stage1.sh <PROJECT_ID>${NC}"
    exit 1
fi

login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${SUPERVISOR_EMAIL}&password=${SUPERVISOR_PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# Получаем проект
project=$(curl -s -X GET "${API_URL}/projects/${PROJECT_ID}" -H "Authorization: Bearer ${TOKEN}")

# Находим ID прогресса этапа 1
stage_progress=$(echo "$project" | jq -r '.stage_progress[] | select(.stage_id==1) | .id')

if [ -z "$stage_progress" ]; then
    echo -e "${RED}Прогресс этапа 1 не найден${NC}"
    exit 1
fi

# Проверка этапа (одобрение)
review_response=$(curl -s -X POST "${API_URL}/projects/${PROJECT_ID}/review-stage" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "status": "approved",
        "comment": "Team formation approved!",
        "answer_reviews": [
            {
                "answer_id": 1,
                "status": "approved",
                "comment": "Good team name"
            },
            {
                "answer_id": 2,
                "status": "approved",
                "comment": "Good team members"
            }
        ]
    }')

if echo "$review_response" | grep -q '"message"'; then
    echo -e "${GREEN}Этап 1 одобрен!${NC}"
else
    echo -e "${RED}Ошибка проверки этапа 1${NC}"
fi