#!/bin/bash

GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
API_URL="http://localhost:8000/api/v1"

echo -e "${CYAN}"
echo "============================================"
echo "   ProjectStars - Полная настройка системы   "
echo "============================================"
echo -e "${NC}"

# Функция для проверки успешности выполнения
check_success() {
    if [ $? -ne 0 ]; then
        echo -e "${RED}Ошибка выполнения. Скрипт остановлен.${NC}"
        exit 1
    fi
}

# Проверка наличия jq
if ! command -v jq &> /dev/null; then
    echo -e "${RED}jq не установлен. Установите: sudo apt-get install jq${NC}"
    exit 1
fi

echo -e "${YELLOW}[1/9] Проверка API...${NC}"
health=$(curl -s "${API_URL}/dev/health" 2>/dev/null)
if echo "$health" | grep -q "DEV"; then
    echo -e "${GREEN}  API доступен${NC}"
else
    echo -e "${RED}  API недоступен. Запустите: docker-compose up -d${NC}"
    exit 1
fi

# ========== ШАГ 1: Создание пользователей ==========
echo -e "${YELLOW}[1/7] Создание пользователей...${NC}"
bash "${SCRIPT_DIR}/create_test_users.sh"
check_success

# ========== ШАГ 2: Создание университета ==========
echo -e "${YELLOW}[2/7] Создание университета...${NC}"
bash "${SCRIPT_DIR}/create_university.sh"
check_success

# ========== ШАГ 3: Добавление супервайзера и админа ==========
echo -e "${YELLOW}[3/7] Добавление супервайзера и админа...${NC}"
bash "${SCRIPT_DIR}/add_supervisor_admin.sh"
check_success

# ========== ШАГ 4: Создание акселератора ==========
echo -e "${YELLOW}[4/7] Создание акселератора...${NC}"
bash "${SCRIPT_DIR}/create_accelerator.sh"
check_success

# ========== ШАГ 5: Создание формы заявки ==========
echo -e "${YELLOW}[5/7] Создание формы заявки...${NC}"
bash "${SCRIPT_DIR}/create_application_form.sh"
check_success

# ========== ШАГ 6: Создание этапов ==========
echo -e "${YELLOW}[6/7] Создание этапов...${NC}"
bash "${SCRIPT_DIR}/create_stages.sh"
check_success

# ========== ШАГ 7: Подача и одобрение заявки ==========
echo -e "${YELLOW}[7/7] Подача и одобрение заявки...${NC}"
bash "${SCRIPT_DIR}/submit_and_approve_application.sh"
check_success

# ========== ШАГ 8: Добавление команды ==========
echo -e "${YELLOW}[8/7] Добавление команды в проект...${NC}"

# Получаем ID проекта
leader_login=$(curl -s -X POST "${API_URL}/auth/login" \
    -H "Content-Type: application/x-www-form-urlencoded" \
    -d "username=leader@gmail.com&password=Qwerty123")
LEADER_TOKEN=$(echo "$leader_login" | grep -o '"access_token":"[^"]*"' | cut -d'"' -f4)

projects=$(curl -s -X GET "${API_URL}/projects/" -H "Authorization: Bearer ${LEADER_TOKEN}")
PROJECT_ID=$(echo "$projects" | jq -r ".[0].id")

if [ -z "$PROJECT_ID" ] || [ "$PROJECT_ID" = "null" ]; then
    echo -e "${RED}Не удалось получить ID проекта${NC}"
    exit 1
fi

echo -e "  ${GREEN}Project ID: ${PROJECT_ID}${NC}"

# Запускаем скрипт добавления команды
if [ -f "${SCRIPT_DIR}/add_team_members.sh" ]; then
    bash "${SCRIPT_DIR}/add_team_members.sh" "$PROJECT_ID"
else
    echo -e "${RED}Файл add_team_members.sh не найден${NC}"
    exit 1
fi

# ========== ШАГ 9: Заполнение этапов ==========
echo -e "${YELLOW}[9/7] Заполнение этапов...${NC}"

# Этап 1 - без проверки
echo -e "  ${YELLOW}Этап 1 (Team Formation)...${NC}"
if [ -f "${SCRIPT_DIR}/fill_stage1.sh" ]; then
    bash "${SCRIPT_DIR}/fill_stage1.sh" "$PROJECT_ID"
    if [ $? -ne 0 ]; then
        echo -e "${RED}Ошибка заполнения этапа 1${NC}"
    else
        echo -e "${GREEN}✓ Этап 1 заполнен${NC}"
    fi
else
    echo -e "${RED}Файл fill_stage1.sh не найден${NC}"
fi

# Этап 2 - с проверкой
echo -e "  ${YELLOW}Этап 2 (Project Proposal)...${NC}"
if [ -f "${SCRIPT_DIR}/fill_stage2.sh" ]; then
    bash "${SCRIPT_DIR}/fill_stage2.sh" "$PROJECT_ID"
    if [ $? -ne 0 ]; then
        echo -e "${RED}Ошибка заполнения этапа 2${NC}"
    else
        echo -e "${GREEN}✓ Этап 2 заполнен${NC}"
    fi
else
    echo -e "${RED}Файл fill_stage2.sh не найден${NC}"
fi

# Проверка этапа 2 супервайзером
echo -e "  ${YELLOW}Проверка этапа 2 супервайзером...${NC}"
if [ -f "${SCRIPT_DIR}/review_stage2.sh" ]; then
    bash "${SCRIPT_DIR}/review_stage2.sh" "$PROJECT_ID"
    if [ $? -ne 0 ]; then
        echo -e "${RED}Ошибка проверки этапа 2${NC}"
    else
        echo -e "${GREEN}✓ Этап 2 проверен и одобрен${NC}"
    fi
else
    echo -e "${RED}Файл review_stage2.sh не найден${NC}"
fi

# Этап 3 - с проверкой
echo -e "  ${YELLOW}Этап 3 (Timeline & Milestones)...${NC}"
if [ -f "${SCRIPT_DIR}/fill_stage3.sh" ]; then
    bash "${SCRIPT_DIR}/fill_stage3.sh" "$PROJECT_ID"
    if [ $? -ne 0 ]; then
        echo -e "${RED}Ошибка заполнения этапа 3${NC}"
    else
        echo -e "${GREEN}✓ Этап 3 заполнен${NC}"
    fi
else
    echo -e "${RED}Файл fill_stage3.sh не найден${NC}"
fi

# Проверка этапа 3 супервайзером
echo -e "  ${YELLOW}Проверка этапа 3 супервайзером...${NC}"
if [ -f "${SCRIPT_DIR}/review_stage3.sh" ]; then
    bash "${SCRIPT_DIR}/review_stage3.sh" "$PROJECT_ID"
    if [ $? -ne 0 ]; then
        echo -e "${RED}Ошибка проверки этапа 3${NC}"
    else
        echo -e "${GREEN}✓ Этап 3 проверен и одобрен${NC}"
    fi
else
    echo -e "${RED}Файл review_stage3.sh не найден${NC}"
fi

# Этап 4 - без проверки
echo -e "  ${YELLOW}Этап 4 (Final Submission)...${NC}"
if [ -f "${SCRIPT_DIR}/fill_stage4.sh" ]; then
    bash "${SCRIPT_DIR}/fill_stage4.sh" "$PROJECT_ID"
    if [ $? -ne 0 ]; then
        echo -e "${RED}Ошибка заполнения этапа 4${NC}"
    else
        echo -e "${GREEN}✓ Этап 4 заполнен${NC}"
    fi
else
    echo -e "${RED}Файл fill_stage4.sh не найден${NC}"
fi

echo ""
echo -e "${CYAN}============================================${NC}"
echo -e "${CYAN}           Настройка завершена!              ${NC}"
echo -e "${CYAN}============================================${NC}"
echo ""
echo -e "Пользователи:"
echo -e "  ${GREEN}superadmin@gmail.com${NC} / Qwerty123 (superadmin)"
echo -e "  ${GREEN}admin@gmail.com${NC}      / Qwerty123 (user)"
echo -e "  ${GREEN}supervisor@gmail.com${NC} / Qwerty123 (user)"
echo -e "  ${GREEN}leader@gmail.com${NC}     / Qwerty123 (user)"
echo -e "  ${GREEN}member-one@gmail.com${NC} / Qwerty123 (user)"
echo -e "  ${GREEN}member-two@gmail.com${NC} / Qwerty123 (user)"
echo -e "  ${GREEN}member-three@gmail.com${NC} / Qwerty123 (user)"
echo ""
echo -e "Университет: ${GREEN}ru-moscow-guu${NC} (State University of Management)"
echo -e "Акселератор: ${GREEN}startup-accelerator-2026${NC}"
echo ""
echo -e "Проект создан, команда сформирована, все этапы заполнены и проверены!"
echo -e "Этап 1 и 4 - без проверки супервайзора"
echo -e "Этап 2 и 3 - проверены супервайзором"
echo ""
echo -e "Для сброса и повторной настройки:"
echo -e "  ${CYAN}docker-compose down -v && docker-compose up -d${NC}"
echo -e "  ${CYAN}bash setup_all.sh${NC}"