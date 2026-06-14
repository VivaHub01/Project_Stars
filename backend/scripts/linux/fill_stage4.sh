#!/bin/bash

API_URL="http://localhost:8000/api/v1"
LEADER_EMAIL="leader@gmail.com"
LEADER_PASSWORD="Qwerty123"
PROJECT_ID=$1

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}Укажите ID проекта: ./fill_stage4.sh <PROJECT_ID>${NC}"
    exit 1
fi

login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${LEADER_EMAIL}&password=${LEADER_PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# Отправка ответов на этап 4
submit_response=$(curl -s -X POST "${API_URL}/projects/${PROJECT_ID}/submit-stage" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "answers": [
            {
                "question_id": 11,
                "value": "https://github.com/starwarriors/project"
            },
            {
                "question_id": 12,
                "value": "https://youtu.be/demo-video"
            }
        ]
    }')

if echo "$submit_response" | grep -q '"message"'; then
    echo -e "${GREEN}Этап 4 успешно заполнен!${NC}"
else
    echo -e "${RED}Ошибка заполнения этапа 4${NC}"
    echo "Ответ API: $submit_response"
    exit 1
fi