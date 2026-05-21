#!/bin/bash

API_URL="http://localhost:8000/api/v1"
PASSWORD="Qwerty123"

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

register_user() {
    local email=$1
    local role=$2
    
    response=$(curl -s -X POST "${API_URL}/auth/register" \
        -H "Content-Type: application/json" \
        -d "{\"email\":\"${email}\",\"password\":\"${PASSWORD}\",\"role\":\"${role}\"}")
    
    if echo "$response" | grep -q '"id"'; then
        echo -e "  ${GREEN}✓${NC} $email создан"
    elif echo "$response" | grep -qi "already registered"; then
        echo -e "  ${YELLOW}⚠${NC} $email уже существует"
    else
        echo -e "  ${RED}✗${NC} Ошибка создания $email"
    fi
}

# Регистрация superadmin
register_user "superadmin@gmail.com" "superadmin"

# Логин superadmin
login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=superadmin@gmail.com&password=${PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# Получаем ID superadmin
me_response=$(curl -s -X GET "${API_URL}/users/me" -H "Authorization: Bearer ${TOKEN}")
ADMIN_ID=$(echo "$me_response" | grep -o '"id":"[^"]*"' | head -1 | cut -d'"' -f4)

# Активируем superadmin
curl -s -X PUT "${API_URL}/users/${ADMIN_ID}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d "{\"disabled\":false,\"role\":\"superadmin\"}" > /dev/null
echo -e "  ${GREEN}✓${NC} superadmin активирован"

# Регистрируем остальных
register_user "admin@gmail.com" "user"
register_user "supervisor@gmail.com" "user"
register_user "leader@gmail.com" "user"
register_user "member-one@gmail.com" "user"
register_user "member-two@gmail.com" "user"
register_user "member-three@gmail.com" "user"

# Активируем всех
users_list=$(curl -s -X GET "${API_URL}/users/?skip=0&limit=100" -H "Authorization: Bearer ${TOKEN}")

echo "$users_list" | grep -o '"id":"[^"]*"\|"disabled":[^,}]*' | paste - - | while read line; do
    user_id=$(echo "$line" | grep -o '"id":"[^"]*"' | cut -d'"' -f4)
    disabled=$(echo "$line" | grep -o '"disabled":[^,}]*' | grep -o 'true\|false')
    
    if [ "$disabled" = "true" ]; then
        curl -s -X PUT "${API_URL}/users/${user_id}" \
            -H "Content-Type: application/json" \
            -H "Authorization: Bearer ${TOKEN}" \
            -d "{\"disabled\":false}" > /dev/null
    fi
done

echo -e "${GREEN}Все пользователи активированы${NC}"