import re
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from flask import current_app
from app import db
from app.models.moderation_rules_tg import ModerationRule
from app.models.moderation_logs_tg import ModerationLog
from app.models.user_warnings_tg import UserWarning
from app.models.user import User
from app.telegram.service import TelegramService

logger = logging.getLogger(__name__)


class ModerationService:
    """Сервис для модерации контента"""

    MUTE_MINUTES_ON_WARN = 10
    MUTE_MINUTES_ON_BLOCK = 30

    DEFAULT_PROFANITY = [
        r'ху[йеюяи]', r'пизд[аеиюя]', r'бля[дт]', r'еба[тть]', r'залуп',
        r'муд[аяеи]', r'срак[аеию]', r'говн[оаеию]', r'пидор', r'гандон',
        r'шлюх[аи]', r'курв[аи]', r'сук[аи]', r'ублюд', r'твар[ьи]',
        r'хуйн[яю]', r'пизд[ец]', r'еблан', r'чмо', r'редиск[аи]',
    ]

    DEFAULT_SPAM_PATTERNS = [
        r'(http|https)://\S+',
        r'@\w+',
        r'\+?\d{10,15}',
        r'\b(купить|продать|заказать|скидка|акция|распродажа)\b',
        r'\b(заработок|деньги|биткоин|крипта|инвестиции)\b',
    ]

    @staticmethod
    def init_default_rules():
        """Инициализация правил модерации (навсякий)"""
        rules = [
            {'type': 'profanity', 'pattern': r'ху[йеюяи]', 'action': 'block', 'severity': 5},
            {'type': 'profanity', 'pattern': r'пизд[аеиюя]', 'action': 'block', 'severity': 5},
            {'type': 'profanity', 'pattern': r'бля[дт]', 'action': 'block', 'severity': 4},
            {'type': 'profanity', 'pattern': r'еба[тть]', 'action': 'block', 'severity': 4},

            {'type': 'advertising', 'pattern': r'(http|https)://\S+', 'action': 'block', 'severity': 3},
            {'type': 'advertising', 'pattern': r'\b(купить|продать|заказать)\b', 'action': 'warn', 'severity': 2},

            {'type': 'spam', 'pattern': r'@\w+', 'action': 'warn', 'severity': 2},
            {'type': 'spam', 'pattern': r'\+?\d{10,15}', 'action': 'block', 'severity': 3},
        ]

        for rule_data in rules:
            existing = ModerationRule.query.filter_by(
                rule_type=rule_data['type'],
                pattern=rule_data['pattern']
            ).first()

            if not existing:
                rule = ModerationRule(
                    rule_type=rule_data['type'],
                    pattern=rule_data['pattern'],
                    action=rule_data['action'],
                    severity=rule_data.get('severity', 1),
                    is_active=True
                )
                db.session.add(rule)

        db.session.commit()
        logger.info("Default moderation rules initialized")

    @staticmethod
    def check_message(text: str, user_id: int, chat_id: str) -> Dict[str, Any]:
        """Проверить сообщение на нарушение правил"""
        result = {
            'is_allowed': True,
            'action': 'allow',
            'rule_id': None,
            'message': None
        }

        rules = ModerationRule.query.filter_by(is_active=True).all()

        print(f"Checking message: {text}")
        print(f"Found {len(rules)} active rules")

        for rule in rules:
            try:
                if re.search(rule.pattern, text, re.IGNORECASE):
                    logger.info(f"Rule matched: {rule.rule_type} - {rule.pattern}")

                    log = ModerationLog(
                        user_id=user_id,
                        chat_id=chat_id,
                        message_text=text[:500],
                        rule_id=rule.id,
                        action_taken=rule.action,
                        created_at=datetime.utcnow()
                    )
                    db.session.add(log)
                    db.session.commit()

                    if rule.action == 'block':
                        result['is_allowed'] = False
                        result['action'] = 'block'
                        result['rule_id'] = rule.id
                        result['message'] = f"⚠️ Сообщение заблокировано (причина: {rule.rule_type})"

                        ModerationService.add_warning(
                            user_id=user_id,
                            reason=f"Нарушение: {rule.rule_type} (rule #{rule.id})",
                            moderator_id=None
                        )

                        user = User.query.get(user_id)
                        # Если автозапрета ещё не случилось — ограничим отправку на время.
                        if user and not user.is_blocked:
                            ModerationService.mute_user(
                                user_id=user_id,
                                minutes=ModerationService.MUTE_MINUTES_ON_BLOCK,
                                reason=f"Модерация: {rule.rule_type}",
                            )

                        return result

                    elif rule.action == 'warn':
                        result['action'] = 'warn'
                        result['rule_id'] = rule.id
                        result['message'] = f"⚠️ Предупреждение: {rule.rule_type}"

                        ModerationService.add_warning(
                            user_id=user_id,
                            reason=f"Предупреждение: {rule.rule_type}",
                            moderator_id=None
                        )

                        user = User.query.get(user_id)
                        # Ограничение отправки после предупреждения (мьют).
                        if user and not user.is_blocked:
                            ModerationService.mute_user(
                                user_id=user_id,
                                minutes=ModerationService.MUTE_MINUTES_ON_WARN,
                                reason=f"Модерация: {rule.rule_type}",
                            )

                        return result

            except Exception as e:
                logger.error(f"Error checking rule {rule.id}: {e}")
                continue

        return result

    @staticmethod
    def add_warning(user_id: int, reason: str, moderator_id: int = None) -> UserWarning:
        """Добавить предупреждение пользователю"""
        warning = UserWarning(
            user_id=user_id,
            reason=reason,
            moderator_id=moderator_id,
            created_at=datetime.utcnow(),
            expires_at=datetime.utcnow() + timedelta(days=30),
            is_active=True
        )
        db.session.add(warning)
        db.session.commit()

        warnings = UserWarning.query.filter_by(
            user_id=user_id,
            is_active=True
        ).count()

        if warnings >= 3:
            user = User.query.get(user_id)
            if user:
                user.is_blocked = True
                user.block_reason = f"Автоблокировка: {warnings} предупреждений"
                user.blocked_at = datetime.utcnow()
                db.session.commit()
                # Блокировка подразумевает вечное ограничение отправки сообщений.
                if hasattr(user, "is_muted"):
                    user.is_muted = False
                    user.muted_until = None
                    db.session.commit()
                logger.info(f"User {user_id} auto-blocked after {warnings} warnings")

        return warning

    @staticmethod
    def mute_user(user_id: int, minutes: int, reason: str | None = None) -> bool:
        """Временно ограничить отправку сообщений пользователем."""
        user = User.query.get(user_id)
        if not user or user.is_blocked:
            return False

        user.is_muted = True
        user.muted_until = datetime.utcnow() + timedelta(minutes=minutes)
        if reason and not user.block_reason:
            # reason может быть не блок-логикой, поэтому храним без гарантий.
            user.block_reason = reason
        db.session.commit()
        return True

    @staticmethod
    def get_user_warnings(user_id: int) -> List[Dict]:
        """Получить предупреждения пользователя"""
        warnings = UserWarning.query.filter_by(
            user_id=user_id,
            is_active=True
        ).order_by(UserWarning.created_at.desc()).all()

        return [{
            'id': w.id,
            'reason': w.reason,
            'created_at': w.created_at.isoformat(),
            'expires_at': w.expires_at.isoformat() if w.expires_at else None,
            'moderator': w.moderator.username if w.moderator else 'Система'
        } for w in warnings]

    @staticmethod
    def get_moderation_stats() -> Dict:
        """Получить статистику модерации"""
        total_rules = ModerationRule.query.count()
        active_rules = ModerationRule.query.filter_by(is_active=True).count()
        total_logs = ModerationLog.query.count()
        total_warnings = UserWarning.query.filter_by(is_active=True).count()
        blocked_users = User.query.filter_by(is_blocked=True).count()

        violations = db.session.query(
            ModerationLog.action_taken,
            db.func.count(ModerationLog.id)
        ).group_by(ModerationLog.action_taken).all()

        return {
            'total_rules': total_rules,
            'active_rules': active_rules,
            'total_logs': total_logs,
            'total_warnings': total_warnings,
            'blocked_users': blocked_users,
            'violations': {v[0]: v[1] for v in violations}
        }

    @staticmethod
    def add_rule(rule_type: str, pattern: str, action: str,
                 description: str = None, severity: int = 1) -> ModerationRule:
        """Добавить правило модерации"""
        rule = ModerationRule(
            rule_type=rule_type,
            pattern=pattern,
            action=action,
            description=description,
            severity=severity,
            is_active=True,
            created_at=datetime.utcnow()
        )
        db.session.add(rule)
        db.session.commit()
        logger.info(f"Moderation rule added: {rule_type} - {pattern}")
        return rule

    @staticmethod
    def toggle_rule(rule_id: int, is_active: bool) -> bool:
        """Включить/выключить правило"""
        rule = ModerationRule.query.get(rule_id)
        if not rule:
            return False

        rule.is_active = is_active
        db.session.commit()
        logger.info(f"Rule {rule_id} toggled to {is_active}")
        return True

    @staticmethod
    def delete_rule(rule_id: int) -> bool:
        """Удалить правило"""
        rule = ModerationRule.query.get(rule_id)
        if not rule:
            return False

        db.session.delete(rule)
        db.session.commit()
        logger.info(f"Rule {rule_id} deleted")
        return True

    @staticmethod
    def unblock_user(user_id: int, moderator_id: int, reason: str = None) -> bool:
        """Разблокировать пользователя"""
        user = User.query.get(user_id)
        if not user or not user.is_blocked:
            return False

        user.is_blocked = False
        user.block_reason = None
        user.blocked_at = None
        user.is_muted = False
        user.muted_until = None
        db.session.commit()

        logger.info(f"User {user_id} unblocked by moderator {moderator_id}")
        return True

    @staticmethod
    def get_blocked_users() -> List[Dict]:
        """Получить список заблокированных пользователей"""
        users = User.query.filter_by(is_blocked=True).all()
        return [{
            'id': u.id,
            'username': u.username,
            'block_reason': u.block_reason,
            'blocked_at': u.blocked_at.isoformat() if u.blocked_at else None
        } for u in users]