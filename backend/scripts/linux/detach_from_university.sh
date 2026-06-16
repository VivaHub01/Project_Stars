#!/bin/bash

API_URL="http://localhost:8000/api/v1"
LEADER_EMAIL="leader@gmail.com"
LEADER_PASSWORD="Qwerty123"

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

# Открепление от университета
echo -e "${GREEN}Открепление от университета...${NC}"
response=$(curl -s -X DELETE "${API_URL}/university/students/detach" \
    -H "Authorization: Bearer ${TOKEN}")

if echo "$response" | grep -q '"message"'; then
    echo -e "${GREEN}Открепление успешно!${NC}"
else
    echo -e "${RED}Ошибка открепления${NC}"
    echo "$response"
    exit 1
fi