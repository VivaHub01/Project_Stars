#!/bin/bash

API_URL="http://localhost:8000/api/v1"
EMAIL="superadmin@gmail.com"
PASSWORD="Qwerty123"

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${EMAIL}&password=${PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

response=$(curl -s -X POST "${API_URL}/university/" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "name": "State University of Management",
        "abbreviation": "guu",
        "region": "ru",
        "city": "moscow",
        "description": "The State University of Management is a leading Russian university in the field of management education.",
        "website": "https://guu.ru",
        "location": "Moscow, Ryazansky Prospekt, 99",
        "is_active": true
    }')

if echo "$response" | grep -q '"slug"'; then
    slug=$(echo "$response" | grep -o '"slug":"[^"]*"' | cut -d'"' -f4)
    echo -e "${GREEN}Университет создан: ${slug}${NC}"
else
    echo -e "${RED}Ошибка создания университета${NC}"
    echo "$response"
fi