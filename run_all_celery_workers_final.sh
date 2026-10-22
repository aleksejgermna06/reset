#!/bin/bash

echo "=================================================="
echo "Запуск Celery воркеров для Detective For Plants"
echo "=================================================="

echo ""
echo "Проверяем Redis..."
if docker ps --filter "name=detective_for_plants-redis-1" --format "{{.Names}}" | grep -q "detective_for_plants-redis-1"; then
    echo "Redis найден: detective_for_plants-redis-1"
else
    echo "Redis не найден!"
    exit 1
fi

echo "Проверяем PostgreSQL..."
if docker ps --filter "name=detective_for_plants-db-1" --format "{{.Names}}" | grep -q "detective_for_plants-db-1"; then
    echo "PostgreSQL найден: detective_for_plants-db-1"
else
    echo "PostgreSQL не найден!"
    exit 1
fi

echo ""
echo "Очищаем старые контейнеры..."
docker ps -a --filter "name=celery" --format "{{.Names}}" | xargs -r docker rm -f

echo ""
echo "Запускаем воркер для анализа фото (СРЕДНИЙ ПРИОРИТЕТ)..."
docker run -d \
  --name celery_analysis \
  --network detective_for_plants_default \
  -e DATABASE_URL="postgresql://postgres:1234@detective_for_plants-db-1:5432/myapp" \
  -e CELERY_BROKER_URL="redis://detective_for_plants-redis-1:6379/0" \
  -e CELERY_RESULT_BACKEND="redis://detective_for_plants-redis-1:6379/1" \
  -e SECRET_KEY="bfwbyfbuwbub2yfyeubfwf8wfbywbe" \
  -e JWT_SECRET_KEY="jwt-secret-kewrbwurb3887wef8w7fwe8f7ewhf8ew7fhw7fh" \
  -e OPENROUTER_API_KEY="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" \
  -v $(pwd):/app \
  detective-celery \
  celery -A app.celery_app worker -Q analysis_queue --concurrency=4 -n worker_analysis_%h --loglevel=info

echo ""
echo "Запускаем воркер для оплат (ВЫСОКИЙ ПРИОРИТЕТ)..."
docker run -d \
  --name celery_payment \
  --network detective_for_plants_default \
  -e DATABASE_URL="postgresql://postgres:1234@detective_for_plants-db-1:5432/myapp" \
  -e CELERY_BROKER_URL="redis://detective_for_plants-redis-1:6379/0" \
  -e CELERY_RESULT_BACKEND="redis://detective_for_plants-redis-1:6379/1" \
  -e SECRET_KEY="bfwbyfbuwbub2yfyeubfwf8wfbywbe" \
  -e JWT_SECRET_KEY="jwt-secret-kewrbwurb3887wef8w7fwe8f7ewhf8ew7fhw7fh" \
  -e OPENROUTER_API_KEY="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" \
  -v $(pwd):/app \
  detective-celery \
  celery -A app.celery_app worker -Q payment_queue --concurrency=2 -n worker_payment_%h --loglevel=info

echo ""
echo "Запускаем воркер для обучения моделей (НИЗКИЙ ПРИОРИТЕТ)..."
docker run -d \
  --name celery_training \
  --network detective_for_plants_default \
  -e DATABASE_URL="postgresql://postgres:1234@detective_for_plants-db-1:5432/myapp" \
  -e CELERY_BROKER_URL="redis://detective_for_plants-redis-1:6379/0" \
  -e CELERY_RESULT_BACKEND="redis://detective_for_plants-redis-1:6379/1" \
  -e SECRET_KEY="bfwbyfbuwbub2yfyeubfwf8wfbywbe" \
  -e JWT_SECRET_KEY="jwt-secret-kewrbwurb3887wef8w7fwe8f7ewhf8ew7fhw7fh" \
  -e OPENROUTER_API_KEY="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" \
  -v $(pwd):/app \
  detective-celery \
  celery -A app.celery_app worker -Q training_queue --concurrency=1 -n worker_training_%h --loglevel=info

echo ""
echo "=================================================="
echo "ВСЕ ВОРКЕРЫ ЗАПУЩЕНЫ!"
echo "=================================================="
echo ""
echo "Проверьте статус:"
echo "   docker ps --filter 'name=celery'"
echo ""
echo "Логи:"
echo "   docker logs -f celery_analysis    # Анализ фото"
echo "   docker logs -f celery_payment     # Оплаты"
echo "   docker logs -f celery_training    # Обучение"
echo ""
echo "Flower (мониторинг):"
echo "   docker run -d --name flower --network detective_for_plants_default \\"
echo "     -e CELERY_BROKER_URL='redis://detective_for_plants-redis-1:6379/0' \\"
echo "     -p 5555:5555 detective-celery \\"
echo "     celery -A app.celery_app flower --port=5555 --address=0.0.0.0"
echo "   → Откройте http://localhost:5555"
echo ""
echo "Проверка задачи: загрузите фото и смотрите логи!"