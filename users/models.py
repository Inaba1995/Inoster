from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    telegram_id = models.BigIntegerField(null=True, blank=True, unique=True)
    telegram_notifications = models.BooleanField(default=False)

    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"

    def __str__(self):
        return self.username

    @property
    def total_cards(self):
        return self.card_set.count()

    @property
    def learned_cards(self):
        return self.card_set.filter(ease__gte=3).count()

    @property
    def due_today(self):
        from datetime import date
        return self.card_set.filter(next_review__lte=date.today()).count()
