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

response=$(curl -s -X POST "${API_URL}/university/${UNIVERSITY_SLUG}/accelerator/" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "name": "Startup Accelerator 2026",
        "description": "University startup accelerator program for innovative projects.",
        "is_active": true
    }')

if echo "$response" | grep -q '"slug"'; then
    accel_slug=$(echo "$response" | grep -o '"slug":"[^"]*"' | cut -d'"' -f4)
    echo -e "${GREEN}Акселератор создан: ${accel_slug}${NC}"
else
    echo -e "${RED}Ошибка создания акселератора${NC}"
    echo "$response"
fi