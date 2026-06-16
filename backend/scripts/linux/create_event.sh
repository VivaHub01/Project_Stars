#!/bin/bash

API_URL="http://localhost:8000/api/v1"
SUPERVISOR_EMAIL="supervisor@gmail.com"
SUPERVISOR_PASSWORD="Qwerty123"
UNIVERSITY_SLUG="ru-moscow-guu"

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Логин супервайзера
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${SUPERVISOR_EMAIL}&password=${SUPERVISOR_PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo -e "${RED}Не удалось получить токен супервайзера${NC}"
    exit 1
fi

echo -e "${GREEN}Токен супервайзера получен${NC}"

# Создание события
echo -e "${YELLOW}Создание события...${NC}"

event_response=$(curl -s -X POST "${API_URL}/events/" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "title": "Тестовое событие",
        "description": "Описание тестового события",
        "location": "Главный корпус, аудитория 101",
        "start_date": "2026-07-01T10:00:00Z",
        "end_date": "2026-07-01T12:00:00Z",
        "max_participants": 20,
        "visibility": "public",
        "is_active": true,
        "status": "published"
    }')

if echo "$event_response" | grep -q '"id"'; then
    EVENT_ID=$(echo "$event_response" | grep -o '"id":"[^"]*"' | cut -d'"' -f4)
    echo -e "${GREEN}Событие создано! ID: ${EVENT_ID}${NC}"
else
    echo -e "${RED}Ошибка создания события${NC}"
    echo "$event_response"
    exit 1
fi