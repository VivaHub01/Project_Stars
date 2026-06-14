#!/bin/bash

API_URL="http://localhost:8000/api/v1"
LEADER_EMAIL="leader@gmail.com"
LEADER_PASSWORD="Qwerty123"
PROJECT_ID=$1

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

if [ -z "$PROJECT_ID" ]; then
    echo -e "${RED}Укажите ID проекта: ./add_team_members.sh <PROJECT_ID>${NC}"
    exit 1
fi

# Логин leader
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${LEADER_EMAIL}&password=${LEADER_PASSWORD}")

LEADER_TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

if [ -z "$LEADER_TOKEN" ]; then
    echo -e "${RED}Не удалось получить токен leader${NC}"
    exit 1
fi

echo -e "${GREEN}Токен leader получен${NC}"

# Добавляем членов команды
echo -e "${YELLOW}Добавление членов команды...${NC}"

# Массив с email-ами членов команды
members=("member-one@gmail.com" "member-two@gmail.com" "member-three@gmail.com")

for email in "${members[@]}"; do
    # Проверяем, состоит ли уже пользователь в команде
    team_members=$(curl -s -X GET "${API_URL}/projects/${PROJECT_ID}/team" \
        -H "Authorization: Bearer ${LEADER_TOKEN}")
    
    if echo "$team_members" | grep -q "$email"; then
        echo -e "  ${YELLOW}⚠ ${email} уже в команде${NC}"
        continue
    fi
    
    # Добавляем пользователя в команду
    response=$(curl -s -X POST "${API_URL}/projects/${PROJECT_ID}/team" \
        -H "Content-Type: application/json" \
        -H "Authorization: Bearer ${LEADER_TOKEN}" \
        -d "{\"user_email\":\"${email}\",\"role\":\"member\"}")
    
    if echo "$response" | grep -q '"user_id"'; then
        echo -e "  ${GREEN}✓ ${email} добавлен в команду${NC}"
    else
        echo -e "  ${RED}✗ Ошибка добавления ${email}${NC}"
        echo "$response"
    fi
done

echo -e "${GREEN}Добавление членов команды завершено${NC}"