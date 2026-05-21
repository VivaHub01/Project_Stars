#!/bin/bash

API_URL="http://localhost:8000/api/v1"
EMAIL="superadmin@gmail.com"
PASSWORD="Qwerty123"
UNIVERSITY_SLUG="ru-moscow-guu"
ACCELERATOR_SLUG="startup-accelerator-2026"

GREEN='\033[0;32m'
NC='\033[0m'

login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${EMAIL}&password=${PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

QUESTION_URL="${API_URL}/university/${UNIVERSITY_SLUG}/accelerator/${ACCELERATOR_SLUG}/application-form/questions"

curl -s -X POST "${QUESTION_URL}" -H "Content-Type: application/json" -H "Authorization: Bearer ${TOKEN}" \
    -d '{"text":"Team Name","description":"Enter the name of your team","question_type":"text","is_required":true,"order":1}' > /dev/null

curl -s -X POST "${QUESTION_URL}" -H "Content-Type: application/json" -H "Authorization: Bearer ${TOKEN}" \
    -d '{"text":"Project Description","description":"Describe your project idea in detail","question_type":"textarea","is_required":true,"order":2}' > /dev/null

curl -s -X POST "${QUESTION_URL}" -H "Content-Type: application/json" -H "Authorization: Bearer ${TOKEN}" \
    -d '{"text":"Team Size","description":"How many people are in your team?","question_type":"integer","is_required":true,"order":3}' > /dev/null

curl -s -X POST "${QUESTION_URL}" -H "Content-Type: application/json" -H "Authorization: Bearer ${TOKEN}" \
    -d '{"text":"Project Stage","description":"What stage is your project currently at?","question_type":"select","is_required":true,"order":4,"options":["Idea","MVP","Beta","Launched"]}' > /dev/null

curl -s -X POST "${QUESTION_URL}" -H "Content-Type: application/json" -H "Authorization: Bearer ${TOKEN}" \
    -d '{"text":"Project Link","description":"Link to your project website or presentation","question_type":"url","is_required":false,"order":5}' > /dev/null

echo -e "${GREEN}Форма заявки создана (5 вопросов)${NC}"