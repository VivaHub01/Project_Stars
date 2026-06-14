#!/bin/bash

API_URL="http://localhost:8000/api/v1"
UNIVERSITY_SLUG="ru-moscow-guu"
ACCELERATOR_SLUG="startup-accelerator-2026"
LEADER_EMAIL="leader@gmail.com"
LEADER_PASSWORD="Qwerty123"
SUPERVISOR_EMAIL="supervisor@gmail.com"
SUPERVISOR_PASSWORD="Qwerty123"

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

# Логин leader
leader_login=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${LEADER_EMAIL}&password=${LEADER_PASSWORD}")
LEADER_TOKEN=$(echo "$leader_login" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# Получаем ID supervisor
supervisors=$(curl -s -X GET "${API_URL}/university/${UNIVERSITY_SLUG}/supervisors" \
    -H "Authorization: Bearer ${LEADER_TOKEN}")
SUPERVISOR_ID=$(echo "$supervisors" | grep -o '"user_id":"[^"]*"' | head -1 | cut -d'"' -f4)

if [ -z "$SUPERVISOR_ID" ]; then
    echo -e "${RED}Supervisor ID не найден! Убедитесь, что supervisor добавлен в университет.${NC}"
    exit 1
fi

echo -e "Supervisor ID: ${SUPERVISOR_ID}"

# Подача заявки
APPLY_URL="${API_URL}/university/${UNIVERSITY_SLUG}/accelerator/${ACCELERATOR_SLUG}/apply"
application_response=$(curl -s -X POST "${APPLY_URL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${LEADER_TOKEN}" \
    -d "{\"supervisor_id\":\"${SUPERVISOR_ID}\",\"answers\":[{\"question_id\":1,\"value\":\"Star Warriors\"},{\"question_id\":2,\"value\":\"AI project management platform\"},{\"question_id\":3,\"value\":\"5\"},{\"question_id\":4,\"value\":\"MVP\"},{\"question_id\":5,\"value\":\"https://github.com/starwarriors\"}]}")

APPLICATION_ID=$(echo "$application_response" | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)
echo -e "${GREEN}Заявка подана (ID: ${APPLICATION_ID})${NC}"

# Логин supervisor
supervisor_login=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${SUPERVISOR_EMAIL}&password=${SUPERVISOR_PASSWORD}")
SUPERVISOR_TOKEN=$(echo "$supervisor_login" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

# Принятие заявки
REVIEW_URL="${API_URL}/university/${UNIVERSITY_SLUG}/accelerator/${ACCELERATOR_SLUG}/applications/${APPLICATION_ID}/review"
review_response=$(curl -s -X POST "${REVIEW_URL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${SUPERVISOR_TOKEN}" \
    -d '{"status":"approved","comment":"Great project! Approved."}')

if echo "$review_response" | grep -q '"message"'; then
    echo -e "${GREEN}Заявка одобрена!${NC}"
    
    # Подождем немного, чтобы проект создался
    sleep 2
    
    # Проверка проекта
    leader_projects=$(curl -s -X GET "${API_URL}/projects/" -H "Authorization: Bearer ${LEADER_TOKEN}")
    project_id=$(echo "$leader_projects" | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)
    project_name=$(echo "$leader_projects" | grep -o '"name":"[^"]*"' | head -1 | cut -d'"' -f4)
    
    if [ -z "$project_id" ]; then
        echo -e "${RED}Проект не создан!${NC}"
        exit 1
    fi
    
    echo -e "${GREEN}Проект создан: ${project_name} (ID: ${project_id})${NC}"
    
    add_member_response=$(curl -s -X POST "${API_URL}/projects/${project_id}/team" \
        -H "Content-Type: application/json" \
        -H "Authorization: Bearer ${LEADER_TOKEN}" \
        -d "{\"user_email\":\"${LEADER_EMAIL}\",\"role\":\"leader\"}")
    
    echo -e "${GREEN}Leader добавлен в команду${NC}"
else
    echo -e "${RED}Ошибка принятия заявки${NC}"
    echo "$review_response"
fi