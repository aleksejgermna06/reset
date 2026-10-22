from app.celery_app import celery
import logging
from datetime import datetime, timedelta
from app import db
from app.finance.payment_users.transaction_enums import TransactionStatus, TransactionType
from app.models.financial_transactions import FinancialTransaction

logger = logging.getLogger(__name__)


@celery.task
def check_failed_payments():
    """
    Проверка неудачных платежей.
    """
    logger.info("Checking failed payments...")

    try:
        cutoff_time = datetime.utcnow() - timedelta(minutes=30)

        failed_transactions = FinancialTransaction.query.filter(
            FinancialTransaction.status.in_(['pending', 'processing']),
            FinancialTransaction.created_at < cutoff_time
        ).all()

        for transaction in failed_transactions:
            logger.warning(
                f"Transaction {transaction.id} (type: {transaction.transaction_type}) "
                f"stuck in status '{transaction.status}' since {transaction.created_at}"
            )

            transaction.status = TransactionStatus.FAILED
            transaction.error_message = "Payment timeout - no update received"
            db.session.add(transaction)

        db.session.commit()
        logger.info(f"Checked {len(failed_transactions)} failed/stuck transactions")

        return {
            "status": "ok",
            "message": f"Checked {len(failed_transactions)} failed transactions",
            "failed_count": len(failed_transactions),
            "timestamp": datetime.utcnow().isoformat()
        }

    except Exception as e:
        logger.error(f"Error checking failed payments: {e}", exc_info=True)
        db.session.rollback()
        return {
            "status": "error",
            "message": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }


@celery.task
def retry_failed_payment(transaction_id: int):
    """
    Повторная попытка обработки неудачного платежа.
    """
    logger.info(f"Retrying failed transaction {transaction_id}...")

    try:
        transaction = FinancialTransaction.query.get(transaction_id)
        if not transaction:
            logger.warning(f"Transaction {transaction_id} not found")
            return {"status": "error", "message": "Transaction not found"}

        if transaction.status != TransactionStatus.FAILED:
            logger.info(f"Transaction {transaction_id} status is '{transaction.status}', not retrying")
            return {
                "status": "skipped",
                "message": f"Transaction status is '{transaction.status}'"
            }

        transaction.status = TransactionStatus.PENDING
        transaction.error_message = None
        db.session.commit()

        logger.info(f"Transaction {transaction_id} reset to pending for retry")

        from app.finance.payment_users.service_payment import PaymentService
        PaymentService().process_payment_callback(transaction_id, {})

        return {
            "status": "ok",
            "message": f"Transaction {transaction_id} queued for retry",
            "transaction_id": transaction_id
        }

    except Exception as e:
        logger.error(f"Error retrying transaction {transaction_id}: {e}", exc_info=True)
        db.session.rollback()
        return {"status": "error", "message": str(e)}


@celery.task
def mark_transaction_as_failed(transaction_id: int, reason: str = None):
    """
    Принудительно отмечает транзакцию как неудачную.
    """
    logger.info(f"Marking transaction {transaction_id} as failed: {reason}")

    try:
        transaction = FinancialTransaction.query.get(transaction_id)
        if not transaction:
            return {"status": "error", "message": "Transaction not found"}

        transaction.status = TransactionStatus.FAILED
        transaction.error_message = reason or "Transaction marked as failed by system"
        db.session.commit()

        logger.info(f"Transaction {transaction_id} marked as failed")

        return {
            "status": "ok",
            "message": f"Transaction {transaction_id} marked as failed",
            "transaction_id": transaction_id
        }

    except Exception as e:
        logger.error(f"Error marking transaction {transaction_id} as failed: {e}", exc_info=True)
        db.session.rollback()
        return {"status": "error", "message": str(e)}


@celery.task
def cleanup_stale_payments():

    try:
        cutoff_time = datetime.utcnow() - timedelta(days=7)

        stale_transactions = FinancialTransaction.query.filter(
            FinancialTransaction.status.in_([TransactionStatus.FAILED, TransactionStatus.REFUNDED]),
            FinancialTransaction.created_at < cutoff_time
        ).all()

        for transaction in stale_transactions:
            logger.info(f"")
            logger.info(
                f"Deleting stale transaction {transaction.id} "
                f"(type: {transaction.transaction_type}, status: {transaction.status}) "
                f"from {transaction.created_at}"
            )
            db.session.delete(transaction)

        db.session.commit()
        logger.info(f"Cleaned up {len(stale_transactions)} stale transactions")

        return {
            "status": "ok",
            "message": f"Cleaned up {len(stale_transactions)} stale transactions",
            "deleted_count": len(stale_transactions)
        }

    except Exception as e:
        logger.error(f"Error cleaning up stale payments: {e}", exc_info=True)
        db.session.rollback()
        return {"status": "error", "message": str(e)}


@celery.task
def process_payment_timeout(transaction_id: int):
    """
    Обработка таймаута платежа.
    """
    logger.info(f"Processing payment timeout for transaction {transaction_id}...")

    try:
        transaction = FinancialTransaction.query.get(transaction_id)
        if not transaction:
            logger.warning(f"Transaction {transaction_id} not found")
            return {"status": "error", "message": "Transaction not found"}

        if transaction.status != TransactionStatus.PENDING:
            logger.info(f"Transaction {transaction_id} status is '{transaction.status}', skipping")
            return {"status": "skipped", "message": "Transaction not pending"}

        if transaction.created_at and (datetime.utcnow() - transaction.created_at) < timedelta(minutes=30):
            logger.info(f"Transaction {transaction_id} is still within timeout window")
            return {"status": "skipped", "message": "Transaction still within timeout window"}

        transaction.status = TransactionStatus.FAILED
        transaction.error_message = "Payment timeout - payment not completed within 30 minutes"
        db.session.commit()

        try:
            from app.run import socketio
            from app.models.notification import Notification
            from app.profiles.enums.notification_type_enum import NotificationType

            notification = Notification(
                to_user_id=transaction.user_id,
                from_user_id=None,
                message=f"Оплата заявки #{transaction.request_id} отменена: превышено время ожидания.",
                notification_type=NotificationType.IN_APP,
                is_read=False
            )
            db.session.add(notification)
            db.session.commit()

            socketio.emit('new_notification', {
                'id': notification.id,
                'message': notification.message,
                'type': 'payment_timeout',
                'request_id': transaction.request_id
            }, room=f'user_{transaction.user_id}')

            logger.info(f"Payment timeout notification sent for transaction {transaction_id}")

        except Exception as e:
            logger.error(f"Failed to send payment timeout notification: {e}")

        return {
            "status": "ok",
            "message": f"Transaction {transaction_id} marked as failed due to timeout",
            "transaction_id": transaction_id
        }

    except Exception as e:
        logger.error(f"Error processing payment timeout for transaction {transaction_id}: {e}", exc_info=True)
        db.session.rollback()
        return {"status": "error", "message": str(e)}


@celery.task
def sync_expert_balance(transaction_id: int):
    """
    Синхронизация баланса эксперта после завершения транзакции.
    """
    logger.info(f"Syncing expert balance for transaction {transaction_id}...")

    try:
        transaction = FinancialTransaction.query.get(transaction_id)
        if not transaction:
            logger.warning(f"Transaction {transaction_id} not found")
            return {"status": "error", "message": "Transaction not found"}

        if transaction.transaction_type != TransactionType.EXPERT_EARNING:
            logger.info(f"Transaction {transaction_id} is not expert_earning, skipping")
            return {"status": "skipped", "message": "Not expert earning"}

        if transaction.status != TransactionStatus.COMPLETED:
            logger.info(f"Transaction {transaction_id} status is '{transaction.status}', skipping")
            return {"status": "skipped", "message": "Transaction not completed"}

        from app.finance.withdrawal_experts.service_expert_finance import ExpertFinanceService

        service = ExpertFinanceService()
        service.credit_expert(
            expert_id=transaction.expert_id,
            amount=transaction.expert_amount,
            request_id=transaction.request_id
        )

        return {
            "status": "ok",
            "message": "Expert balance synced successfully",
            "transaction_id": transaction_id,
            "expert_id": transaction.expert_id,
            "amount": float(transaction.expert_amount) if transaction.expert_amount else 0
        }

    except Exception as e:
        logger.error(f"Error syncing expert balance for transaction {transaction_id}: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}