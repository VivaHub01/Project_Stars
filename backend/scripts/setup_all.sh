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

echo -e "${YELLOW}[1/7] Проверка API...${NC}"
health=$(curl -s "${API_URL}/dev/health" 2>/dev/null)
if echo "$health" | grep -q "DEV"; then
    echo -e "${GREEN}  API доступен${NC}"
else
    echo -e "${RED}  API недоступен. Запустите: docker-compose up -d${NC}"
    exit 1
fi

echo -e "${YELLOW}[2/7] Создание пользователей...${NC}"
bash "${SCRIPT_DIR}/create_test_users.sh"

echo -e "${YELLOW}[3/7] Создание университета...${NC}"
bash "${SCRIPT_DIR}/create_university.sh"

echo -e "${YELLOW}[4/7] Создание акселератора...${NC}"
bash "${SCRIPT_DIR}/create_accelerator.sh"

echo -e "${YELLOW}[5/7] Добавление supervisor и admin...${NC}"
bash "${SCRIPT_DIR}/add_supervisor_admin.sh"

echo -e "${YELLOW}[6/7] Создание формы заявки...${NC}"
bash "${SCRIPT_DIR}/create_application_form.sh"

echo -e "${YELLOW}[7/7] Создание этапов...${NC}"
bash "${SCRIPT_DIR}/create_stages.sh"

echo ""
echo -e "${CYAN}============================================${NC}"
echo -e "${CYAN}           Настройка завершена!              ${NC}"
echo -e "${CYAN}============================================${NC}"
echo ""
echo -e "Пользователи:"
echo -e "  ${GREEN}superadmin@gmail.com${NC} / Qwerty123 (superadmin)"
echo -e "  ${GREEN}leader@gmail.com${NC}     / Qwerty123 (user)"
echo -e "  ${GREEN}member-one@gmail.com${NC} / Qwerty123 (user)"
echo -e "  ${GREEN}member-two@gmail.com${NC} / Qwerty123 (user)"
echo -e "  ${GREEN}member-three@gmail.com${NC} / Qwerty123 (user)"
echo ""
echo -e "Университет: ${GREEN}ru-moscow-guu${NC}"
echo -e "Акселератор: ${GREEN}startup-accelerator-2026${NC}"
echo ""
echo -e "Подать заявку: ${CYAN}bash submit_and_approve_application.sh${NC}"