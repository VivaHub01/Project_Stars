#!/bin/bash

API_URL="http://localhost:8000/api/v1"
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}============================================${NC}"
echo -e "${CYAN}   Тестирование Analytics API   ${NC}"
echo -e "${CYAN}============================================${NC}"
echo ""

# Проверка наличия jq
if ! command -v jq &> /dev/null; then
    echo -e "${RED}jq не установлен. Установите: sudo apt-get install jq${NC}"
    exit 1
fi

# Функция для логина и получения токена
login_user() {
    local email=$1
    local password=$2
    
    login_response=$(curl -s -X POST "${API_URL}/auth/login" \
        -H "Content-Type: application/x-www-form-urlencoded" \
        -d "username=${email}&password=${password}")
    
    TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)
    
    echo "$TOKEN"
}

# Функция для тестирования эндпоинта
test_endpoint() {
    local token=$1
    local endpoint=$2
    local description=$3
    
    echo -e "${YELLOW}Тестирование: ${description}${NC}"
    
    response=$(curl -s -X GET "${API_URL}${endpoint}" \
        -H "Authorization: Bearer ${token}")
    
    if echo "$response" | jq -e . >/dev/null 2>&1; then
        echo -e "${GREEN}✓ Успешно${NC}"
        echo "$response" | jq '.' | head -50
        echo ""
        return 0
    else
        echo -e "${RED}✗ Ошибка${NC}"
        echo "$response"
        echo ""
        return 1
    fi
}

# Функция для тестирования списков
test_list_endpoint() {
    local token=$1
    local endpoint=$2
    local description=$3
    local filter=$4
    
    echo -e "${YELLOW}Тестирование списка: ${description}${NC}"
    
    if [ -n "$filter" ]; then
        response=$(curl -s -X GET "${API_URL}${endpoint}?${filter}" \
            -H "Authorization: Bearer ${token}")
    else
        response=$(curl -s -X GET "${API_URL}${endpoint}" \
            -H "Authorization: Bearer ${token}")
    fi
    
    if echo "$response" | jq -e . >/dev/null 2>&1; then
        COUNT=$(echo "$response" | jq 'length')
        echo -e "${GREEN}✓ Успешно (${COUNT} записей)${NC}"
        echo "$response" | jq '.[:3]' | head -30
        echo ""
        return 0
    else
        echo -e "${RED}✗ Ошибка${NC}"
        echo "$response"
        echo ""
        return 1
    fi
}

# ===== ТЕСТ 1: Суперадмин =====
echo -e "${CYAN}[1/6] Тестирование с ролью SUPERADMIN${NC}"
echo ""

SUPERADMIN_TOKEN=$(login_user "superadmin@gmail.com" "Qwerty123")

if [ -z "$SUPERADMIN_TOKEN" ]; then
    echo -e "${RED}Не удалось получить токен superadmin${NC}"
    exit 1
fi

echo -e "${GREEN}Токен superadmin получен${NC}"
echo ""

# Тестируем все эндпоинты
test_endpoint "$SUPERADMIN_TOKEN" "/analytics/overview" "Общая статистика (superadmin)"
test_endpoint "$SUPERADMIN_TOKEN" "/analytics/projects" "Статистика проектов (superadmin)"
test_endpoint "$SUPERADMIN_TOKEN" "/analytics/events" "Статистика событий (superadmin)"
test_endpoint "$SUPERADMIN_TOKEN" "/analytics/universities" "Статистика университетов (superadmin)"
test_endpoint "$SUPERADMIN_TOKEN" "/analytics/users" "Статистика пользователей (superadmin)"
test_endpoint "$SUPERADMIN_TOKEN" "/analytics/activity?period=month" "Активность (superadmin)"

# Тестируем списки
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/projects/list" "Список проектов (superadmin)"
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/events/list" "Список событий (superadmin)"
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/universities/list" "Список университетов (superadmin)"
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/users/list" "Список пользователей (superadmin)"

# ===== ТЕСТ 2: Админ =====
echo -e "${CYAN}[2/6] Тестирование с ролью ADMIN${NC}"
echo ""

ADMIN_TOKEN=$(login_user "admin@gmail.com" "Qwerty123")

if [ -z "$ADMIN_TOKEN" ]; then
    echo -e "${RED}Не удалось получить токен admin${NC}"
    exit 1
fi

echo -e "${GREEN}Токен admin получен${NC}"
echo ""

# Тестируем все эндпоинты
test_endpoint "$ADMIN_TOKEN" "/analytics/overview" "Общая статистика (admin - только свой университет)"
test_endpoint "$ADMIN_TOKEN" "/analytics/projects" "Статистика проектов (admin - только свой университет)"
test_endpoint "$ADMIN_TOKEN" "/analytics/events" "Статистика событий (admin - только свой университет)"
test_endpoint "$ADMIN_TOKEN" "/analytics/universities" "Статистика университетов (admin - только свой университет)"
test_endpoint "$ADMIN_TOKEN" "/analytics/users" "Статистика пользователей (admin - все пользователи)"
test_endpoint "$ADMIN_TOKEN" "/analytics/activity?period=month" "Активность (admin - только свой университет)"

# Тестируем списки
test_list_endpoint "$ADMIN_TOKEN" "/analytics/projects/list" "Список проектов (admin - только свой университет)"
test_list_endpoint "$ADMIN_TOKEN" "/analytics/events/list" "Список событий (admin - только свой университет)"
test_list_endpoint "$ADMIN_TOKEN" "/analytics/universities/list" "Список университетов (admin - только свой университет)"
test_list_endpoint "$ADMIN_TOKEN" "/analytics/users/list" "Список пользователей (admin - все пользователи)"

# ===== ТЕСТ 3: Супервайзер =====
echo -e "${CYAN}[3/6] Тестирование с ролью SUPERVISOR${NC}"
echo ""

SUPERVISOR_TOKEN=$(login_user "supervisor@gmail.com" "Qwerty123")

if [ -z "$SUPERVISOR_TOKEN" ]; then
    echo -e "${RED}Не удалось получить токен supervisor${NC}"
    exit 1
fi

echo -e "${GREEN}Токен supervisor получен${NC}"
echo ""

# Тестируем все эндпоинты
test_endpoint "$SUPERVISOR_TOKEN" "/analytics/overview" "Общая статистика (supervisor - только свои проекты)"
test_endpoint "$SUPERVISOR_TOKEN" "/analytics/projects" "Статистика проектов (supervisor - только свои проекты)"
test_endpoint "$SUPERVISOR_TOKEN" "/analytics/events" "Статистика событий (supervisor - только университеты, где работает)"
test_endpoint "$SUPERVISOR_TOKEN" "/analytics/universities" "Статистика университетов (supervisor - только университеты, где работает)"
test_endpoint "$SUPERVISOR_TOKEN" "/analytics/users" "Статистика пользователей (supervisor - все пользователи)"
test_endpoint "$SUPERVISOR_TOKEN" "/analytics/activity?period=month" "Активность (supervisor - только свои проекты)"

# Тестируем списки
test_list_endpoint "$SUPERVISOR_TOKEN" "/analytics/projects/list" "Список проектов (supervisor - только свои проекты)"
test_list_endpoint "$SUPERVISOR_TOKEN" "/analytics/events/list" "Список событий (supervisor - только университеты, где работает)"
test_list_endpoint "$SUPERVISOR_TOKEN" "/analytics/universities/list" "Список университетов (supervisor - только университеты, где работает)"
test_list_endpoint "$SUPERVISOR_TOKEN" "/analytics/users/list" "Список пользователей (supervisor - все пользователи)"

# ===== ТЕСТ 5: Фильтрация списков =====
echo -e "${CYAN}[5/6] Тестирование фильтрации списков${NC}"
echo ""

# Проекты по статусу
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/projects/list" "Фильтр: активные проекты" "status=active"
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/projects/list" "Фильтр: завершенные проекты" "status=completed"

# События по статусу
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/events/list" "Фильтр: предстоящие события" "status=upcoming"
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/events/list" "Фильтр: завершенные события" "status=completed"

# Университеты по статусу
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/universities/list" "Фильтр: активные университеты" "is_active=true"
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/universities/list" "Фильтр: неактивные университеты" "is_active=false"

# Пользователи по роли
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/users/list" "Фильтр: супервайзеры" "role=supervisor"
test_list_endpoint "$SUPERADMIN_TOKEN" "/analytics/users/list" "Фильтр: администраторы" "role=admin"

# ===== ТЕСТ 6: Проверка количества записей =====
echo -e "${CYAN}[6/6] Проверка согласованности данных${NC}"
echo ""

# Получаем статистику и сравниваем с количеством записей в списках
overview=$(curl -s -X GET "${API_URL}/analytics/overview" \
    -H "Authorization: Bearer ${SUPERADMIN_TOKEN}")

projects_total=$(echo "$overview" | jq '.total_projects')
projects_list=$(curl -s -X GET "${API_URL}/analytics/projects/list" \
    -H "Authorization: Bearer ${SUPERADMIN_TOKEN}")
projects_list_count=$(echo "$projects_list" | jq 'length')

if [ "$projects_total" -eq "$projects_list_count" ]; then
    echo -e "${GREEN}✓ Количество проектов совпадает: ${projects_total}${NC}"
else
    echo -e "${YELLOW}⚠ Количество проектов не совпадает: статистика=${projects_total}, список=${projects_list_count}${NC}"
fi

events_total=$(echo "$overview" | jq '.total_events')
events_list=$(curl -s -X GET "${API_URL}/analytics/events/list" \
    -H "Authorization: Bearer ${SUPERADMIN_TOKEN}")
events_list_count=$(echo "$events_list" | jq 'length')

if [ "$events_total" -eq "$events_list_count" ]; then
    echo -e "${GREEN}✓ Количество событий совпадает: ${events_total}${NC}"
else
    echo -e "${YELLOW}⚠ Количество событий не совпадает: статистика=${events_total}, список=${events_list_count}${NC}"
fi

universities_total=$(echo "$overview" | jq '.total_universities')
universities_list=$(curl -s -X GET "${API_URL}/analytics/universities/list" \
    -H "Authorization: Bearer ${SUPERADMIN_TOKEN}")
universities_list_count=$(echo "$universities_list" | jq 'length')

if [ "$universities_total" -eq "$universities_list_count" ]; then
    echo -e "${GREEN}✓ Количество университетов совпадает: ${universities_total}${NC}"
else
    echo -e "${YELLOW}⚠ Количество университетов не совпадает: статистика=${universities_total}, список=${universities_list_count}${NC}"
fi

users_total=$(echo "$overview" | jq '.total_users')
users_list=$(curl -s -X GET "${API_URL}/analytics/users/list" \
    -H "Authorization: Bearer ${SUPERADMIN_TOKEN}")
users_list_count=$(echo "$users_list" | jq 'length')

if [ "$users_total" -eq "$users_list_count" ]; then
    echo -e "${GREEN}✓ Количество пользователей совпадает: ${users_total}${NC}"
else
    echo -e "${YELLOW}⚠ Количество пользователей не совпадает: статистика=${users_total}, список=${users_list_count}${NC}"
fi

echo ""
echo -e "${CYAN}============================================${NC}"
echo -e "${CYAN}   Тестирование завершено!   ${NC}"
echo -e "${CYAN}============================================${NC}"