#!/bin/bash

API_URL="http://localhost:8000/api/v1"
LEADER_EMAIL="leader@gmail.com"
LEADER_PASSWORD="Qwerty123"
UNIVERSITY_SLUG="ru-moscow-guu"

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

# Логин лидера
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${LEADER_EMAIL}&password=${LEADER_PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo -e "${RED}Не удалось получить токен${NC}"
    exit 1
fi

# Подача заявки на прикрепление
echo -e "${GREEN}Подача заявки на прикрепление к университету ${UNIVERSITY_SLUG}...${NC}"
response=$(curl -s -X POST "${API_URL}/university/${UNIVERSITY_SLUG}/students/apply" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "email": "leader@gmail.com",
        "name": "Leader",
        "surname": "User",
        "patronymic": "",
        "phone_number": "+1234567890",
        "group": "ИУ-21-1",
        "direction_of_training": "Информатика и вычислительная техника"
    }')

if echo "$response" | grep -q '"id"'; then
    APPLICATION_ID=$(echo "$response" | grep -o '"id":[0-9]*' | cut -d':' -f2)
    echo -e "${GREEN}Заявка подана! ID: ${APPLICATION_ID}${NC}"
else
    echo -e "${RED}Ошибка подачи заявки${NC}"
    echo "$response"
    exit 1
fi