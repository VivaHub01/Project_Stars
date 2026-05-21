#!/bin/bash

# fill_stage1.sh
API_URL="http://localhost:8000/api/v1"
LEADER_EMAIL="leader@gmail.com"
LEADER_PASSWORD="Qwerty123"

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo "=== Заполнение первого этапа ==="

# Логин leader
echo "Логин leader..."
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${LEADER_EMAIL}&password=${LEADER_PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# Получаем проекты leader
echo "Получение проектов..."
projects=$(curl -s -X GET "${API_URL}/projects/" -H "Authorization: Bearer ${TOKEN}")
PROJECT_ID=$(echo "$projects" | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)

if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}Проекты не найдены. Сначала запустите submit_and_approve_application.sh${NC}"
    exit 1
fi
echo "Проект ID: $PROJECT_ID"

# Получаем детали проекта чтобы узнать вопросы первого этапа
echo "Получение деталей проекта..."
project=$(curl -s -X GET "${API_URL}/projects/${PROJECT_ID}" -H "Authorization: Bearer ${TOKEN}")

# Извлекаем ID вопросов первого этапа
echo "Поиск вопросов первого этапа..."

# Отправляем ответы на первый этап
echo "Отправка ответов на этап 1..."

submit_response=$(curl -s -X POST "${API_URL}/projects/${PROJECT_ID}/submit-stage" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "answers": [
            {
                "question_id": 1,
                "value": "Our project solves the problem of inefficient team collaboration in remote work environments. Teams struggle with task management, communication, and tracking progress across different time zones."
            },
            {
                "question_id": 2,
                "value": "Our target audience includes remote teams, freelance collectives, startups with distributed workforce, and companies transitioning to hybrid work models. Estimated market size is 50M+ knowledge workers globally."
            },
            {
                "question_id": 3,
                "value": "Our unique value proposition is an AI-powered assistant that automatically prioritizes tasks, schedules meetings based on team availability, and provides real-time productivity insights. Unlike competitors, we integrate with 50+ tools and use ML to predict project bottlenecks."
            },
            {
                "question_id": 4,
                "value": "AI/ML"
            }
        ]
    }')

if echo "$submit_response" | grep -q '"message"'; then
    echo -e "${GREEN}Этап 1 успешно заполнен!${NC}"
    echo "Ответ: $submit_response"
else
    echo -e "${RED}Ошибка заполнения этапа${NC}"
    echo "Ответ: $submit_response"
fi

echo ""
echo "=== Готово ==="