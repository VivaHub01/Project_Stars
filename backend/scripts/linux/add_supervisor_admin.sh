#!/bin/bash

API_URL="http://localhost:8000/api/v1"
SUPERADMIN_EMAIL="superadmin@gmail.com"
ADMIN_EMAIL="admin@gmail.com"
SUPERVISOR_EMAIL="supervisor@gmail.com"
PASSWORD="Qwerty123"
UNIVERSITY_SLUG="ru-moscow-guu"

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

# Логин суперадмина
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${SUPERADMIN_EMAIL}&password=${PASSWORD}")

SUPERADMIN_TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# 1. Добавление админа (суперадмин добавляет)
admin_response=$(curl -s -X POST "${API_URL}/university/${UNIVERSITY_SLUG}/admins/${ADMIN_EMAIL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${SUPERADMIN_TOKEN}")

if echo "$admin_response" | grep -q '"message"'; then
    echo -e "${GREEN}Admin добавлен${NC}"
else
    echo -e "${RED}Ошибка добавления admin${NC}"
    exit 1
fi

# Логин админа
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${ADMIN_EMAIL}&password=${PASSWORD}")

ADMIN_TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# 2. Добавление супервайзера (админ добавляет)
supervisor_response=$(curl -s -X POST "${API_URL}/university/${UNIVERSITY_SLUG}/supervisors/${SUPERVISOR_EMAIL}?university=State%20University%20of%20Management&region=ru" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${ADMIN_TOKEN}")

if echo "$supervisor_response" | grep -q '"message"'; then
    echo -e "${GREEN}Supervisor добавлен${NC}"
else
    echo -e "${RED}Ошибка добавления supervisor${NC}"
    exit 1
fi