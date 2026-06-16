#!/bin/bash

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
API_URL="http://localhost:8000/api/v1"
UNIVERSITY_SLUG="ru-moscow-guu"

echo -e "${CYAN}============================================${NC}"
echo -e "${CYAN}   Тестирование событий и студентов   ${NC}"
echo -e "${CYAN}============================================${NC}"

# Получаем токен супервайзера для создания события
SUPERVISOR_EMAIL="supervisor@gmail.com"
SUPERVISOR_PASSWORD="Qwerty123"
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${SUPERVISOR_EMAIL}&password=${SUPERVISOR_PASSWORD}")
TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
    echo -e "${RED}Не удалось получить токен супервайзера${NC}"
    exit 1
fi

# 1. Создание события
echo -e "${YELLOW}[1/8] Создание события...${NC}"
event_response=$(curl -s -X POST "${API_URL}/events/university/${UNIVERSITY_SLUG}" \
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
    echo -e "${GREEN}✓ Событие создано! ID: ${EVENT_ID}${NC}"
else
    echo -e "${RED}✗ Ошибка создания события${NC}"
    echo "$event_response"
    exit 1
fi

# 2. Получение всех событий
echo -e "${YELLOW}[2/8] Получение всех событий...${NC}"
all_events=$(curl -s -X GET "${API_URL}/events/" \
    -H "Authorization: Bearer ${TOKEN}")
echo "$all_events" | jq '.'
echo -e "${GREEN}✓ События получены${NC}"

# 3. Регистрация на событие
echo -e "${YELLOW}[3/8] Регистрация на событие...${NC}"
LEADER_EMAIL="leader@gmail.com"
LEADER_PASSWORD="Qwerty123"
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${LEADER_EMAIL}&password=${LEADER_PASSWORD}")
LEADER_TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

if [ -z "$LEADER_TOKEN" ]; then
    echo -e "${RED}Не удалось получить токен лидера${NC}"
    exit 1
fi

register_response=$(curl -s -X POST "${API_URL}/events/${EVENT_ID}/register" \
    -H "Authorization: Bearer ${LEADER_TOKEN}")

if echo "$register_response" | grep -q '"message"'; then
    echo -e "${GREEN}✓ Регистрация успешна!${NC}"
else
    echo -e "${RED}✗ Ошибка регистрации${NC}"
    echo "$register_response"
    exit 1
fi

# 4. Подача заявки на прикрепление к университету
echo -e "${YELLOW}[4/8] Подача заявки на прикрепление...${NC}"
apply_response=$(curl -s -X POST "${API_URL}/university/${UNIVERSITY_SLUG}/students/apply" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${LEADER_TOKEN}" \
    -d '{
        "email": "leader@gmail.com",
        "name": "Leader",
        "surname": "User",
        "patronymic": "",
        "phone_number": "+1234567890",
        "group": "ИУ-21-1",
        "direction_of_training": "Информатика и вычислительная техника"
    }')

if echo "$apply_response" | grep -q '"id"'; then
    APPLICATION_ID=$(echo "$apply_response" | grep -o '"id":[0-9]*' | cut -d':' -f2)
    echo -e "${GREEN}✓ Заявка подана! ID: ${APPLICATION_ID}${NC}"
else
    echo -e "${RED}✗ Ошибка подачи заявки${NC}"
    echo "$apply_response"
    exit 1
fi

# 5. Получение списка заявок (супервайзер)
echo -e "${YELLOW}[5/8] Получение списка заявок...${NC}"
applications=$(curl -s -X GET "${API_URL}/university/${UNIVERSITY_SLUG}/students/applications" \
    -H "Authorization: Bearer ${TOKEN}")
echo "$applications" | jq '.'
echo -e "${GREEN}✓ Заявки получены${NC}"

# 6. Рассмотрение заявки супервайзером
echo -e "${YELLOW}[6/7] Рассмотрение заявки супервайзером...${NC}"
review_response=$(curl -s -X POST "${API_URL}/university/${UNIVERSITY_SLUG}/students/applications/${APPLICATION_ID}/review" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{"status": "approved", "comment": "Добро пожаловать в университет!"}')

if echo "$review_response" | grep -q '"status":"approved"'; then
    echo -e "${GREEN}✓ Заявка одобрена!${NC}"
else
    echo -e "${RED}✗ Ошибка рассмотрения заявки${NC}"
    echo "$review_response"
    exit 1
fi

# 7. Получение статуса прикрепления
echo -e "${YELLOW}[7/8] Получение статуса прикрепления...${NC}"
status_response=$(curl -s -X GET "${API_URL}/university/${UNIVERSITY_SLUG}/students/status" \
    -H "Authorization: Bearer ${LEADER_TOKEN}")

if echo "$status_response" | jq -e . >/dev/null 2>&1; then
    echo "$status_response" | jq '.'
    echo -e "${GREEN}✓ Статус получен${NC}"
else
    echo -e "${YELLOW}⚠ Статус не является JSON: $status_response${NC}"
fi

# 8. Открепление от университета
echo -e "${YELLOW}[8/8] Открепление от университета...${NC}"
detach_response=$(curl -s -X DELETE "${API_URL}/university/${UNIVERSITY_SLUG}/students/detach" \
    -H "Authorization: Bearer ${LEADER_TOKEN}")

if echo "$detach_response" | grep -q '"message"'; then
    echo -e "${GREEN}✓ Открепление успешно!${NC}"
else
    echo -e "${RED}✗ Ошибка открепления${NC}"
    echo "$detach_response"
    exit 1
fi

echo -e "${CYAN}============================================${NC}"
echo -e "${CYAN}   Все тесты пройдены!   ${NC}"
echo -e "${CYAN}============================================${NC}"