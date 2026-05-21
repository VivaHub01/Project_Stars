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
QUESTION_URL="${API_URL}/university/${UNIVERSITY_SLUG}/accelerator/${ACCELERATOR_SLUG}/questions"

# Этап 1: Idea & Concept
echo "Создание этапа 1..."
stage1=$(curl -s -X POST "${STAGE_URL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "name": "Idea & Concept",
        "description": "Define your project idea, target audience and value proposition",
        "order": 1,
        "requires_supervisor_review": true,
        "is_active": true,
        "questions": [
            {
                "text": "What problem does your project solve?",
                "description": "Describe the main problem your target audience faces",
                "question_type": "textarea",
                "is_required": true,
                "order": 1
            },
            {
                "text": "Who is your target audience?",
                "description": "Describe your ideal users or customers",
                "question_type": "textarea",
                "is_required": true,
                "order": 2
            },
            {
                "text": "What is your unique value proposition?",
                "description": "What makes your solution different from competitors?",
                "question_type": "textarea",
                "is_required": true,
                "order": 3
            },
            {
                "text": "Project category",
                "description": "Select the category that best fits your project",
                "question_type": "select",
                "is_required": true,
                "order": 4,
                "options": ["EdTech", "FinTech", "HealthTech", "GreenTech", "AI/ML", "E-commerce", "Other"]
            }
        ]
    }')

if echo "$stage1" | grep -q '"id"'; then
    echo -e "  ${GREEN}✓${NC} Этап 1 создан с 4 вопросами"
else
    echo -e "  ${RED}✗${NC} Ошибка создания этапа 1"
fi

# Этап 2: MVP & Prototype
echo "Создание этапа 2..."
stage2=$(curl -s -X POST "${STAGE_URL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "name": "MVP & Prototype",
        "description": "Develop a minimum viable product and present your prototype",
        "order": 2,
        "requires_supervisor_review": true,
        "is_active": true,
        "questions": [
            {
                "text": "Describe your MVP features",
                "description": "List the core features of your minimum viable product",
                "question_type": "textarea",
                "is_required": true,
                "order": 1
            },
            {
                "text": "Technology stack",
                "description": "What technologies are you using to build your product?",
                "question_type": "text",
                "is_required": true,
                "order": 2
            },
            {
                "text": "Prototype or demo link",
                "description": "Provide a link to your prototype or demo video",
                "question_type": "url",
                "is_required": false,
                "order": 3
            },
            {
                "text": "Did you conduct user testing?",
                "description": "Have you tested your MVP with real users?",
                "question_type": "boolean",
                "is_required": true,
                "order": 4
            }
        ]
    }')

if echo "$stage2" | grep -q '"id"'; then
    echo -e "  ${GREEN}✓${NC} Этап 2 создан с 4 вопросами"
else
    echo -e "  ${RED}✗${NC} Ошибка создания этапа 2"
fi

# Этап 3: Business Model
echo "Создание этапа 3..."
stage3=$(curl -s -X POST "${STAGE_URL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "name": "Business Model",
        "description": "Define your business model, monetization strategy and financial projections",
        "order": 3,
        "requires_supervisor_review": true,
        "is_active": true,
        "questions": [
            {
                "text": "Revenue model",
                "description": "How will your project generate revenue?",
                "question_type": "select",
                "is_required": true,
                "order": 1,
                "options": ["Subscription", "Freemium", "Advertising", "Transaction fees", "Licensing", "Other"]
            },
            {
                "text": "Target market size",
                "description": "Estimated number of potential users/customers",
                "question_type": "integer",
                "is_required": true,
                "order": 2
            },
            {
                "text": "Financial projections for year 1",
                "description": "Describe your expected revenue and expenses for the first year",
                "question_type": "textarea",
                "is_required": true,
                "order": 3
            }
        ]
    }')

if echo "$stage3" | grep -q '"id"'; then
    echo -e "  ${GREEN}✓${NC} Этап 3 создан с 3 вопросами"
else
    echo -e "  ${RED}✗${NC} Ошибка создания этапа 3"
fi

# Этап 4: Final Presentation
echo "Создание этапа 4..."
stage4=$(curl -s -X POST "${STAGE_URL}" \
    -H "Content-Type: application/json" \
    -H "Authorization: Bearer ${TOKEN}" \
    -d '{
        "name": "Final Presentation",
        "description": "Prepare and deliver your final pitch presentation",
        "order": 4,
        "requires_supervisor_review": true,
        "is_active": true,
        "questions": [
            {
                "text": "Presentation link",
                "description": "Link to your pitch deck or presentation",
                "question_type": "url",
                "is_required": true,
                "order": 1
            },
            {
                "text": "Key achievements",
                "description": "List your key achievements during the accelerator program",
                "question_type": "textarea",
                "is_required": true,
                "order": 2
            },
            {
                "text": "Next steps after accelerator",
                "description": "What are your plans after completing the program?",
                "question_type": "textarea",
                "is_required": true,
                "order": 3
            }
        ]
    }')

if echo "$stage4" | grep -q '"id"'; then
    echo -e "  ${GREEN}✓${NC} Этап 4 создан с 3 вопросами"
else
    echo -e "  ${RED}✗${NC} Ошибка создания этапа 4"
fi

echo -e "${GREEN}Этапы и вопросы созданы (4 этапа, 14 вопросов)${NC}"