#!/bin/bash

API_URL="http://localhost:8000/api/v1"
SUPERVISOR_EMAIL="supervisor@gmail.com"
SUPERVISOR_PASSWORD="Qwerty123"
UNIVERSITY_SLUG="ru-moscow-guu"
APPLICATION_ID=$1

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

if [ -z "$APPLICATION_ID" ]; then
    echo -e "${RED}Укажите ID заявки: ./review_student_application.sh <APPLICATION_ID>${NC}"
    exit 1
fi

# Логин супервайзера
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${SUPERVISOR_EMAIL}&password=${SUPERVISOR_PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo -e "${RED}Не удалось получить токен${NC}"
    exit 1
fi

# Получение списка заявок
echo -e "${GREEN}Получение списка заявок...${NC}"
applications=$(curl -s -X GET "${API_URL}/university/${UNIVERSITY_SLUG}/students/applications" \
    -H "Authorization: Bearer ${TOKEN}")

echo "$applications" | jq '.'

# Рассмотрение заявки (одобрение)
echo -e "${GREEN}Одобрение заявки ${APPLICATION_ID}...${NC}"
response=$(curl -s -X POST "${API_URL}/university/${UNIVERSITY_SLUG}/students/applications/${APPLICATION_ID}/review" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{"status": "approved", "comment": "Добро пожаловать в университет!"}')

if echo "$response" | grep -q '"status":"approved"'; then
    echo -e "${GREEN}Заявка одобрена!${NC}"
else
    echo -e "${RED}Ошибка рассмотрения заявки${NC}"
    echo "$response"
    exit 1
fi