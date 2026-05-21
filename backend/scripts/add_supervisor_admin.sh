#!/bin/bash

API_URL="http://localhost:8000/api/v1"
EMAIL="superadmin@gmail.com"
PASSWORD="Qwerty123"
UNIVERSITY_SLUG="ru-moscow-guu"

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${EMAIL}&password=${PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# Добавление supervisor
response=$(curl -s -X POST "${API_URL}/university/${UNIVERSITY_SLUG}/supervisors/supervisor@gmail.com?university=State%20University%20of%20Management&region=ru" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}")

if echo "$response" | grep -q '"message"'; then
    echo -e "${GREEN}Supervisor добавлен${NC}"
else
    echo -e "${RED}Ошибка добавления supervisor${NC}"
fi

# Добавление admin
response=$(curl -s -X POST "${API_URL}/university/${UNIVERSITY_SLUG}/admins/admin@gmail.com" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}")

if echo "$response" | grep -q '"message"'; then
    echo -e "${GREEN}Admin добавлен${NC}"
else
    echo -e "${RED}Ошибка добавления admin${NC}"
fi