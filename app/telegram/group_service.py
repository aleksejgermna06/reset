import logging
import requests
from typing import Optional, Dict, Any, List
from datetime import datetime
from flask import current_app
from app import db
from app.models.chat_group import ChatGroup
from app.models.user import User
from app.models.request import Request
from app.models.expert_response import ExpertResponse
from app.telegram.service import TelegramService
from app.telegram.utils import send_telegram_message

logger = logging.getLogger(__name__)


class GroupService:
    """Сервис для управления групповыми чатами"""

    @staticmethod
    def get_bot_token() -> Optional[str]:
        """Получить токен бота"""
        return current_app.config.get('TELEGRAM_BOT_TOKEN')

    @staticmethod
    def get_free_group() -> Optional[ChatGroup]:
        """Получить свободную группу из пула"""
        group = ChatGroup.query.filter_by(status='free').first()
        if group:
            logger.info(f"✅ Found free group: {group.group_id}")
        else:
            logger.warning("⚠️ No free groups available!")
        return group

    @staticmethod
    def get_group_stats() -> Dict[str, Any]:
        """Получить статистику по группам"""
        total = ChatGroup.query.count()
        free = ChatGroup.query.filter_by(status='free').count()
        occupied = ChatGroup.query.filter_by(status='occupied').count()
        closed = ChatGroup.query.filter_by(status='closed').count()

        return {
            'total': total,
            'free': free,
            'occupied': occupied,
            'closed': closed,
            'available': free > 0,
            'usage_percent': round((occupied / total * 100) if total > 0 else 0, 2)
        }

    @staticmethod
    def get_group_by_request(request_id: int) -> Optional[ChatGroup]:
        """Получить группу по ID заявки"""
        return ChatGroup.query.filter_by(
            request_id=request_id,
            status='occupied'
        ).first()

    @staticmethod
    def get_group_by_id(group_id: str) -> Optional[ChatGroup]:
        """Получить группу по Telegram ID"""
        return ChatGroup.query.filter_by(group_id=group_id).first()

    @staticmethod
    def get_user_group(user_id: int) -> Optional[ChatGroup]:
        """Получить активную группу пользователя"""
        return ChatGroup.query.filter(
            (ChatGroup.client_id == user_id) | (ChatGroup.expert_id == user_id),
            ChatGroup.status == 'occupied'
        ).first()

    @staticmethod
    def occupy_group(group: ChatGroup, request_id: int,
                     client_id: int, expert_id: int) -> bool:
        """Занять группу для заявки"""
        try:
            bot_token = GroupService.get_bot_token()
            if not bot_token:
                logger.error("❌ Bot token not configured")
                return False

            request = Request.query.get(request_id)
            client = User.query.get(client_id)
            expert = User.query.get(expert_id)

            if not request or not client or not expert:
                logger.error(f"❌ Invalid data: request={request}, client={client}, expert={expert}")
                return False

            logger.info(f"📝 Creating chat for request #{request_id}")
            logger.info(f"👤 Client: {client.username} (ID: {client.id})")
            logger.info(f"👨‍🔬 Expert: {expert.username} (ID: {expert.id})")
            logger.info(f"📦 Group: {group.group_id}")

            description = request.description[:40] + "..." if len(request.description) > 40 else request.description
            new_title = f"🌿 Заявка #{request_id}: {description}"

            url = f"https://api.telegram.org/bot{bot_token}/setChatTitle"
            response = requests.post(url, json={
                'chat_id': group.group_id,
                'title': new_title
            })

            if not response.ok:
                logger.error(f"❌ Failed to set chat title: {response.text}")
                return False

            logger.info(f"✅ Chat title set to: {new_title}")

            client_integration = None
            if client.telegram_integration:
                if hasattr(client.telegram_integration, '__iter__'):
                    client_integration = client.telegram_integration[0] if len(
                        client.telegram_integration) > 0 else None
                else:
                    client_integration = client.telegram_integration

            expert_integration = None
            if expert.telegram_integration:
                if hasattr(expert.telegram_integration, '__iter__'):
                    expert_integration = expert.telegram_integration[0] if len(
                        expert.telegram_integration) > 0 else None
                else:
                    expert_integration = expert.telegram_integration

            invite_link = None
            url = f"https://api.telegram.org/bot{bot_token}/createChatInviteLink"
            response = requests.post(url, json={
                'chat_id': group.group_id,
                'member_limit': 1,
                'creates_join_request': False
            })

            if response.ok:
                result = response.json().get('result', {})
                invite_link = result.get('invite_link')
                group.invite_link = invite_link
                logger.info(f"✅ Invite link created: {invite_link}")
            else:
                logger.warning(f"⚠️ Failed to create invite link: {response.text}")

            added_users = []

            if client_integration and client_integration.is_active:
                chat_id_to_add = client_integration.chat_id
                if chat_id_to_add:
                    url = f"https://api.telegram.org/bot{bot_token}/addChatMember"
                    response = requests.post(url, json={
                        'chat_id': group.group_id,
                        'user_id': chat_id_to_add
                    })
                    if response.ok:
                        logger.info(f"✅ Added client to group: {chat_id_to_add}")
                        added_users.append(('Клиент', chat_id_to_add))
                    else:
                        logger.warning(f"⚠️ Failed to add client: {response.text}")

            if expert_integration and expert_integration.is_active:
                chat_id_to_add = expert_integration.chat_id
                if chat_id_to_add:
                    url = f"https://api.telegram.org/bot{bot_token}/addChatMember"
                    response = requests.post(url, json={
                        'chat_id': group.group_id,
                        'user_id': chat_id_to_add
                    })
                    if response.ok:
                        logger.info(f"✅ Added expert to group: {chat_id_to_add}")
                        added_users.append(('Эксперт', chat_id_to_add))
                    else:
                        logger.warning(f"⚠️ Failed to add expert: {response.text}")

            if invite_link:
                if client_integration and client_integration.is_active:
                    send_telegram_message(
                        client_integration.chat_id,
                        f"🔗 <b>Ссылка на чат по заявке #{request_id}</b>\n\n"
                        f"📋 Заявка: #{request_id}\n"
                        f"👨‍🔬 Эксперт: {expert.username}\n\n"
                        f"Перейдите по ссылке, чтобы войти в чат:\n"
                        f"<code>{invite_link}</code>\n\n"
                        f"💡 <i>Если ссылка не работает, попробуйте позже</i>"
                    )

                if expert_integration and expert_integration.is_active:
                    send_telegram_message(
                        expert_integration.chat_id,
                        f"🔗 <b>Ссылка на чат по заявке #{request_id}</b>\n\n"
                        f"📋 Заявка: #{request_id}\n"
                        f"👤 Клиент: {client.username}\n\n"
                        f"Перейдите по ссылке, чтобы войти в чат:\n"
                        f"<code>{invite_link}</code>\n\n"
                        f"💡 <i>Если ссылка не работает, попробуйте позже</i>"
                    )

            group.status = 'occupied'
            group.request_id = request_id
            group.client_id = client_id
            group.expert_id = expert_id
            group.occupied_at = datetime.utcnow()

            welcome_text = f"""
    🎉 <b>Чат по заявке открыт!</b>

    📋 <b>Заявка #{request_id}</b>
    👤 <b>Клиент:</b> {client.username}
    👨‍🔬 <b>Эксперт:</b> {expert.username}

    📝 <b>Описание:</b> {request.description}

    ━━━━━━━━━━━━━━━━━
    💡 <i>Общайтесь здесь. Все сообщения сохраняются.</i>
    🌿 <i>Detective for Plants</i>
    """

            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            requests.post(url, json={
                'chat_id': group.group_id,
                'text': welcome_text,
                'parse_mode': 'HTML'
            })

            db.session.commit()
            logger.info(f"✅ Group {group.group_id} occupied for request #{request_id}")

            if client_integration and client_integration.is_active:
                success_message = f"✅ Чат по заявке #{request_id} создан!\n\n"
                if added_users:
                    success_message += f"👥 Добавлены участники: {', '.join([f'{name} (ID: {id})' for name, id in added_users])}\n"
                if invite_link:
                    success_message += f"\n🔗 Ссылка-приглашение: {invite_link}\n"
                if not added_users and invite_link:
                    success_message += f"\n⚠️ Участники не были добавлены автоматически.\nПерейдите по ссылке выше для входа в чат."

                send_telegram_message(client_integration.chat_id, success_message)

            return True

        except Exception as e:
            logger.error(f"❌ Error occupying group: {e}")
            import traceback
            traceback.print_exc()
            db.session.rollback()
            return False

    @staticmethod
    def revoke_invite_link(group_id: str, invite_link: str) -> bool:
        """Отозвать ссылку-приглашение"""
        try:
            bot_token = GroupService.get_bot_token()
            if not bot_token or not invite_link:
                return False

            url = f"https://api.telegram.org/bot{bot_token}/revokeChatInviteLink"
            response = requests.post(url, json={
                'chat_id': group_id,
                'invite_link': invite_link
            })

            if response.ok:
                logger.info(f"Invite link revoked: {invite_link}")
                return True
            else:
                logger.warning(f"Failed to revoke link: {response.text}")
                return False

        except Exception as e:
            logger.error(f"Error revoking invite link: {e}")
            return False

    @staticmethod
    def close_group(group: ChatGroup) -> bool:
        """Закрыть группу после завершения диалога"""
        try:
            bot_token = GroupService.get_bot_token()
            if not bot_token:
                logger.error("Bot token not configured")
                return False

            if group.status != 'occupied':
                logger.warning(f"Group {group.group_id} is not occupied (status: {group.status})")
                return False

            logger.info(f"Closing group {group.group_id} for request #{group.request_id}")

            if group.invite_link:
                revoke_url = f"https://api.telegram.org/bot{bot_token}/revokeChatInviteLink"
                response = requests.post(revoke_url, json={
                    'chat_id': group.group_id,
                    'invite_link': group.invite_link
                })
                if response.ok:
                    logger.info(f"Invite link revoked")
                else:
                    logger.warning(f"Failed to revoke link: {response.text}")

            url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
            message = """
📌 <b>Чат закрыт</b>

Спасибо за использование <b>Detective for Plants</b>! 🌿

<i>Если у вас остались вопросы, создайте новую заявку.</i>
"""
            requests.post(url, json={
                'chat_id': group.group_id,
                'text': message,
                'parse_mode': 'HTML'
            })

            url = f"https://api.telegram.org/bot{bot_token}/getChatAdministrators"
            response = requests.get(url, json={'chat_id': group.group_id})

            if response.ok:
                admins = response.json().get('result', [])
                for admin in admins:
                    user_id = admin.get('user', {}).get('id')

                    if user_id and user_id != bot_token.split(':')[0]:
                        url = f"https://api.telegram.org/bot{bot_token}/banChatMember"
                        requests.post(url, json={
                            'chat_id': group.group_id,
                            'user_id': user_id
                        })
                        logger.info(f"✅ Removed user {user_id} from group")

            url = f"https://api.telegram.org/bot{bot_token}/setChatTitle"
            requests.post(url, json={
                'chat_id': group.group_id,
                'title': f"📦 Группа #{group.id} (свободна)"
            })

            group.status = 'free'
            group.request_id = None
            group.client_id = None
            group.expert_id = None
            group.invite_link = None
            group.closed_at = datetime.utcnow()
            db.session.commit()

            logger.info(f"Group {group.group_id} closed and returned to pool")
            return True

        except Exception as e:
            logger.error(f"Error closing group: {e}")
            db.session.rollback()
            return False

    @staticmethod
    def create_group_pool(count: int = 10, prefix: str = "📦 Группа") -> List[Dict[str, Any]]:
        groups = []
        for i in range(count):

            group = ChatGroup(
                group_id=f"-100{1000000000 + i}",  # Заглушка
                status='free',
                extra_data={'name': f"{prefix} #{i + 1}"}
            )
            db.session.add(group)
            groups.append(group)

        db.session.commit()
        logger.info(f"Created {count} groups in pool")
        return [g.to_dict() for g in groups]

    @staticmethod
    def get_group_info(group_id: str) -> Optional[Dict[str, Any]]:
        """Получить информацию о группе из Telegram"""
        try:
            bot_token = GroupService.get_bot_token()
            if not bot_token:
                return None

            url = f"https://api.telegram.org/bot{bot_token}/getChat"
            response = requests.get(url, json={'chat_id': group_id})

            if response.ok:
                return response.json().get('result', {})
            else:
                logger.error(f"Failed to get group info: {response.text}")
                return None

        except Exception as e:
            logger.error(f"Error getting group info: {e}")
            return None