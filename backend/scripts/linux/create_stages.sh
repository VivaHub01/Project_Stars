#!/bin/bash

API_URL="http://localhost:8000/api/v1"
EMAIL="superadmin@gmail.com"
PASSWORD="Qwerty123"
UNIVERSITY_SLUG="ru-moscow-guu"
ACCELERATOR_SLUG="startup-accelerator-2026"

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

login_response=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=${EMAIL}&password=${PASSWORD}")

TOKEN=$(echo "$login_response" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

STAGE_URL="${API_URL}/university/${UNIVERSITY_SLUG}/accelerator/${ACCELERATOR_SLUG}/stages"

# Этап 1: Без проверки супервайзера (автоматическое одобрение)
echo "Создание этапа 1 (без проверки)..."
stage1=$(curl -s -X POST "${STAGE_URL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "name": "Team Formation",
        "description": "Form your team and define roles",
        "order": 1,
        "requires_supervisor_review": false,
        "is_active": true,
        "questions": [
            {
                "text": "Team name",
                "description": "Choose a name for your team",
                "question_type": "text",
                "is_required": true,
                "order": 1
            },
            {
                "text": "Team members (comma separated)",
                "description": "List all team members with roles",
                "question_type": "textarea",
                "is_required": true,
                "order": 2
            }
        ]
    }')

if echo "$stage1" | grep -q '"id"'; then
    echo -e "  ${GREEN}✓${NC} Этап 1 создан (без проверки)"
else
    echo -e "  ${RED}✗${NC} Ошибка создания этапа 1"
fi

# Этап 2: С проверкой и загрузкой файла
echo "Создание этапа 2 (с проверкой и файлом)..."
stage2=$(curl -s -X POST "${STAGE_URL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "name": "Project Proposal",
        "description": "Submit your project proposal with documentation",
        "order": 2,
        "requires_supervisor_review": true,
        "is_active": true,
        "questions": [
            {
                "text": "Project title",
                "description": "Give your project a title",
                "question_type": "text",
                "is_required": true,
                "order": 1
            },
            {
                "text": "Project description",
                "description": "Describe your project in detail",
                "question_type": "textarea",
                "is_required": true,
                "order": 2
            },
            {
                "text": "Team size",
                "description": "How many people in your team?",
                "question_type": "integer",
                "is_required": true,
                "order": 3
            },
            {
                "text": "Project category",
                "description": "Select the project category",
                "question_type": "select",
                "is_required": true,
                "order": 4,
                "options": ["Web", "Mobile", "AI/ML", "IoT", "Blockchain", "Other"]
            },
            {
                "text": "Project logo",
                "description": "Upload your project logo (optional)",
                "question_type": "file",
                "is_required": false,
                "order": 5
            }
        ]
    }')

if echo "$stage2" | grep -q '"id"'; then
    echo -e "  ${GREEN}✓${NC} Этап 2 создан (с проверкой и файлом)"
else
    echo -e "  ${RED}✗${NC} Ошибка создания этапа 2"
fi

# Этап 3: С проверкой и датой
echo "Создание этапа 3 (с проверкой и датой)..."
stage3=$(curl -s -X POST "${STAGE_URL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "name": "Timeline & Milestones",
        "description": "Define your project timeline and key milestones",
        "order": 3,
        "requires_supervisor_review": true,
        "is_active": true,
        "questions": [
            {
                "text": "Project start date",
                "description": "When do you plan to start?",
                "question_type": "date",
                "is_required": true,
                "order": 1
            },
            {
                "text": "Expected completion date",
                "description": "When do you expect to complete?",
                "question_type": "date",
                "is_required": true,
                "order": 2
            },
            {
                "text": "Key milestones",
                "description": "List your key milestones",
                "question_type": "textarea",
                "is_required": true,
                "order": 3
            }
        ]
    }')

if echo "$stage3" | grep -q '"id"'; then
    echo -e "  ${GREEN}✓${NC} Этап 3 создан (с проверкой и датой)"
else
    echo -e "  ${RED}✗${NC} Ошибка создания этапа 3"
fi

# Этап 4: Без проверки (финальный)
echo "Создание этапа 4 (без проверки)..."
stage4=$(curl -s -X POST "${STAGE_URL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "name": "Final Submission",
        "description": "Submit your final project deliverables",
        "order": 4,
        "requires_supervisor_review": false,
        "is_active": true,
        "questions": [
            {
                "text": "Project URL",
                "description": "Link to your project repository or website",
                "question_type": "url",
                "is_required": true,
                "order": 1
            },
            {
                "text": "Demo video URL",
                "description": "Link to your demo video",
                "question_type": "url",
                "is_required": false,
                "order": 2
            }
        ]
    }')

if echo "$stage4" | grep -q '"id"'; then
    echo -e "  ${GREEN}✓${NC} Этап 4 создан (без проверки)"
else
    echo -e "  ${RED}✗${NC} Ошибка создания этапа 4"
fi

echo -e "${GREEN}Все этапы созданы (4 этапа, разные типы вопросов)${NC}"