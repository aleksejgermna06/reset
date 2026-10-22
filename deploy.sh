#!/bin/bash

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}=================================================="
echo -e "Деплой Detective For Plants"
echo -e "==================================================${NC}"

echo -e "${YELLOW}Загружаем изменения из git...${NC}"
git pull origin main

echo -e "${YELLOW}Пересобираем и запускаем контейнеры...${NC}"
docker-compose down
docker-compose up -d --build

echo -e "${YELLOW}Применяем миграции базы данных...${NC}"
docker-compose exec -T web flask db upgrade || echo -e "${RED}Миграции не применены (возможно, нет изменений)${NC}"

echo -e "${YELLOW}Проверяем здоровье сервисов...${NC}"
sleep 10

if curl -s -f http://localhost:5000/health > /dev/null; then
    echo -e "${GREEN}Сервисы работают!${NC}"
else
    echo -e "${RED}Сервисы не отвечают!${NC}"
    exit 1
fi

echo -e "${YELLOW}Очищаем старые образы...${NC}"
docker system prune -f

echo -e "${GREEN}=================================================="
echo -e "Деплой завершен успешно!"
echo -e "==================================================${NC}"