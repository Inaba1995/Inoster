from django.db import models
from django.conf import settings
from datetime import date, timedelta


class Card(models.Model):
    LEVELS = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    word = models.CharField(max_length=300)
    translation = models.CharField(max_length=500)
    example = models.TextField(blank=True)
    note = models.TextField(blank=True)
    level = models.CharField(max_length=20, choices=LEVELS, default="beginner")
    language = models.CharField(max_length=50, default="en")

    # SM-2 fields
    ease = models.FloatField(default=2.5)
    interval = models.IntegerField(default=0)
    repetitions = models.IntegerField(default=0)
    next_review = models.DateField(default=date.today)
    last_reviewed = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["next_review"]

    def __str__(self):
        return f"{self.word} → {self.translation}"

    def review(self, quality: int):
        from cards.sm2 import sm2_review
        result = sm2_review(self, quality)
        for key, value in result.items():
            setattr(self, key, value)
        self.save()
        ReviewLog.objects.create(
            card=self,
            user=self.user,
            quality=quality,
            ease=self.ease,
            interval=self.interval,
        )

    def get_audio_path(self):
        return f"tts/{self.user.id}/{self.word}.mp3"


class ReviewLog(models.Model):
    card = models.ForeignKey(Card, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    quality = models.IntegerField(help_text="0-5 rating")
    ease = models.FloatField()
    interval = models.IntegerField()
    reviewed_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-reviewed_at"]

    def __str__(self):
        return f"{self.card.word} ({self.quality}/5)"
