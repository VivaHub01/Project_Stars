#!/bin/bash

API_URL="http://localhost:8000/api/v1"
LEADER_EMAIL="leader@gmail.com"
LEADER_PASSWORD="Qwerty123"
EVENT_ID=$1

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

if [ -z "$EVENT_ID" ]; then
    echo -e "${RED}Укажите ID события: ./register_for_event.sh <EVENT_ID>${NC}"
    exit 1
fi

# Логин лидера
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${LEADER_EMAIL}&password=${LEADER_PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo -e "${RED}Не удалось получить токен${NC}"
    exit 1
fi

# Регистрация на событие
echo -e "${GREEN}Регистрация на событие ${EVENT_ID}...${NC}"
response=$(curl -s -X POST "${API_URL}/events/${EVENT_ID}/register" \
    -H "Authorization: Bearer ${TOKEN}")

if echo "$response" | grep -q '"message"'; then
    echo -e "${GREEN}Регистрация успешна!${NC}"
else
    echo -e "${RED}Ошибка регистрации${NC}"
    echo "$response"
    exit 1
fi