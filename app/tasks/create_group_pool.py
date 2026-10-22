# scripts/create_group_pool.py
# !/usr/bin/env python
import sys
import os
sys.path.insert(0, '/app')

from app import create_app, db
from app.models.chat_group import ChatGroup


def create_pool():
    """Создать пул групп"""
    app = create_app()
    with app.app_context():
        print("🚀 Создание пула групп...")

        # ВАЖНО: Замените на реальные ID групп!
        # Как получить ID группы:
        # 1. Создать группу в Telegram
        # 2. Добавить бота в группу
        # 3. Отправить любое сообщение в группу
        # 4. Бот получит update с chat_id группы
        # 5. Использовать этот ID

        group_ids = [
            '-1004424884095',
            '-1003945165360',
            '-1004387341829',
        ]

        if not group_ids:
            print("⚠️ Сначала укажите реальные ID групп в скрипте!")
            print("Как получить ID группы:")
            print("1. Создайте группу в Telegram")
            print("2. Добавьте бота в группу")
            print("3. Напишите любое сообщение в группе")
            print("4. Проверьте логи бота: docker compose logs web")
            print("5. Найдите chat_id в логах")
            return

        created = 0
        for i, group_id in enumerate(group_ids):
            existing = ChatGroup.query.filter_by(group_id=group_id).first()
            if existing:
                print(f"⚠️ Группа {group_id} уже существует")
                continue

            group = ChatGroup(
                group_id=group_id,
                status='free',
                extra_data={'name': f"📦 Группа #{i + 1}"}
            )
            db.session.add(group)
            created += 1
            print(f"✅ Добавлена группа #{i + 1}: {group_id}")

        db.session.commit()
        print(f"\n🎉 Создано {created} групп в пуле!")


def show_pool():
    """Показать текущий пул групп"""
    app = create_app()
    with app.app_context():
        groups = ChatGroup.query.all()
        print(f"\n📊 Текущий пул групп ({len(groups)}):")
        for g in groups:
            print(f"  #{g.id}: {g.group_id} - {g.status} (extra: {g.extra_data})")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        action = sys.argv[1]
        if action == "create":
            create_pool()
        elif action == "show":
            show_pool()
        else:
            print("Использование:")
            print("  python create_group_pool.py create  - создать пул групп")
            print("  python create_group_pool.py show    - показать текущий пул")
    else:
        show_pool()