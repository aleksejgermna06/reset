import click
from flask.cli import with_appcontext
from app.models.idempotency_key import IdempotencyKey
from app.finance.webhook_dispatcher.service_webhook import WebhookService


@click.command('cleanup-idempotency')
@with_appcontext
def cleanup_idempotency():
    try:
        deleted = IdempotencyKey.cleanup_expired()
        click.echo(f"Deleted {deleted} expired idempotency keys")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)


@click.command('retry-webhooks')
@with_appcontext
def retry_webhooks():
    try:
        count = WebhookService.retry_dead_webhooks()
        click.echo(f"Retried {count} dead webhooks")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)


@click.command('reset-rate-limits')
@click.argument('user_id', type=int)
@click.option('--action', default=None, help='Specific action to reset')
@with_appcontext
def reset_rate_limits(user_id: int, action: str = None):
    from app.finance.webhook_dispatcher.service_rate_limit import RateLimitService

    try:
        service = RateLimitService()
        service.reset_limits(user_id, action)
        action_msg = f" for action '{action}'" if action else ""
        click.echo(f"Reset rate limits{action_msg} for user {user_id}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)


def register_commands(app):
    app.cli.add_command(cleanup_idempotency)
    app.cli.add_command(retry_webhooks)
    app.cli.add_command(reset_rate_limits)