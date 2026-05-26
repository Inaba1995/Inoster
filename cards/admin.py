from django.contrib import admin
from .models import Card, ReviewLog


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    list_display = ["word", "translation", "user", "level", "ease", "interval", "next_review"]
    list_filter = ["level", "language"]
    search_fields = ["word", "translation"]


@admin.register(ReviewLog)
class ReviewLogAdmin(admin.ModelAdmin):
    list_display = ["card", "user", "quality", "ease", "interval", "reviewed_at"]
