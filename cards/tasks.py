from celery import shared_task
from django.conf import settings
from datetime import date
import logging

logger = logging.getLogger(__name__)


@shared_task
def send_due_reminders():
    from users.models import User
    from cards.models import Card
    from bot.main import send_telegram_message

    users = User.objects.filter(telegram_id__isnull=False, telegram_notifications=True)
    sent = 0
    for user in users:
        due = Card.objects.filter(user=user, next_review__lte=date.today()).count()
        if due > 0:
            try:
                send_telegram_message(
                    user.telegram_id,
                    f"📚 You have {due} card(s) due for review today!\n"
                    f"Open your app or reply with /today to see them.",
                )
                sent += 1
            except Exception as e:
                logger.exception("Failed to send reminder to %s", user.telegram_id)
    logger.info("send_due_reminders: sent to %d users", sent)
    return sent
