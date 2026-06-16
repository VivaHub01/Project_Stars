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

# Получение статуса прикрепления
echo -e "${GREEN}Получение статуса прикрепления к университету ${UNIVERSITY_SLUG}...${NC}"
response=$(curl -s -X GET "${API_URL}/university/${UNIVERSITY_SLUG}/students/status" \
    -H "Authorization: Bearer ${TOKEN}")

echo "$response" | jq '.'