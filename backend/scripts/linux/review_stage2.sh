#!/bin/bash

API_URL="http://localhost:8000/api/v1"
SUPERVISOR_EMAIL="supervisor@gmail.com"
SUPERVISOR_PASSWORD="Qwerty123"
PROJECT_ID=$1

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}Укажите ID проекта: ./review_stage2.sh <PROJECT_ID>${NC}"
    exit 1
fi

login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${SUPERVISOR_EMAIL}&password=${SUPERVISOR_PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# Получаем проект
project=$(curl -s -X GET "${API_URL}/projects/${PROJECT_ID}" -H "Authorization: Bearer ${TOKEN}")

# Находим stage_progress для этапа 2
stage_progress=$(echo "$project" | jq -r '.stage_progress[] | select(.stage_id==2)')

if [ -z "$stage_progress" ]; then
    echo -e "${RED}Прогресс этапа 2 не найден${NC}"
    exit 1
fi

stage_status=$(echo "$stage_progress" | jq -r '.status')

if [ "$stage_status" != "awaiting_review" ]; then
    echo -e "${RED}Этап 2 не ожидает проверки. Статус: $stage_status${NC}"
    exit 1
fi

# Получаем ответы этапа 2
stage2=$(echo "$project" | jq -r '.accelerator[] | select(.id==2)')
answer_ids=$(echo "$stage2" | jq -r '.answers[].id')

if [ -z "$answer_ids" ]; then
    echo -e "${YELLOW}Ответы этапа 2 не найдены, создаём пустой answer_reviews${NC}"
    answer_reviews="[]"
else
    # Формируем answer_reviews
    answer_reviews="[]"
    for id in $answer_ids; do
        answer_reviews=$(echo "$answer_reviews" | jq --arg id "$id" '. + [{"answer_id": ($id|tonumber), "status": "approved", "comment": "Approved"}]')
    done
fi

# Проверка этапа (ОДОБРЕНИЕ)
review_response=$(curl -s -X POST "${API_URL}/projects/${PROJECT_ID}/review-stage" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d "{ \"status\": \"approved\", \"comment\": \"Great project! Approved.\", \"answer_reviews\": $answer_reviews }")

if echo "$review_response" | grep -q '"message"'; then
    echo -e "${GREEN}Этап 2 одобрен!${NC}"
else
    echo -e "${RED}Ошибка проверки этапа 2${NC}"
    echo "$review_response"
    exit 1
fi