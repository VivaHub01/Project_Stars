#!/bin/bash

API_URL="http://localhost:8000/api/v1"
LEADER_EMAIL="leader@gmail.com"
LEADER_PASSWORD="Qwerty123"
PROJECT_ID=$1

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}Укажите ID проекта: ./fill_stage1.sh <PROJECT_ID>${NC}"
    exit 1
fi

login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${LEADER_EMAIL}&password=${LEADER_PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# Отправка ответов на этап 1
submit_response=$(curl -s -X POST "${API_URL}/projects/${PROJECT_ID}/submit-stage" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "answers": [
            {
                "question_id": 1,
                "value": "Star Warriors"
            },
            {
                "question_id": 2,
                "value": "Leader: John Doe, Developer: Jane Smith, Designer: Bob Johnson"
            }
        ]
    }')

if echo "$submit_response" | grep -q '"message"'; then
    echo -e "${GREEN}Этап 1 успешно заполнен!${NC}"
else
    echo -e "${RED}Ошибка заполнения этапа 1${NC}"
fi