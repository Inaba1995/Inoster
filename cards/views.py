from django.shortcuts import render, get_object_or_404, redirect
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from datetime import date

from .models import Card, ReviewLog
from .sm2 import get_due_cards, sm2_review
from .tts import get_audio_url


class IndexView(LoginRequiredMixin, View):
    template_name = "cards/index.html"

    def get(self, request):
        due_cards = get_due_cards(request.user)
        total = request.user.total_cards
        learned = request.user.learned_cards
        due_count = due_cards.count()
        return render(request, self.template_name, {
            "due_cards": due_cards[:5],
            "due_count": due_count,
            "total": total,
            "learned": learned,
        })


class CardListView(LoginRequiredMixin, View):
    template_name = "cards/list.html"

    def get(self, request):
        level = request.GET.get("level", "")
        cards = Card.objects.filter(user=request.user)
        if level:
            cards = cards.filter(level=level)
        return render(request, self.template_name, {
            "cards": cards,
            "current_level": level,
            "levels": Card.LEVELS,
        })


class CardCreateView(LoginRequiredMixin, View):
    template_name = "cards/form.html"

    def get(self, request):
        return render(request, self.template_name, {"card": None})

    def post(self, request):
        word = request.POST.get("word", "").strip()
        translation = request.POST.get("translation", "").strip()
        if not word or not translation:
            messages.error(request, "Word and translation are required.")
            return render(request, self.template_name, {"card": None})
        Card.objects.create(
            user=request.user,
            word=word,
            translation=translation,
            example=request.POST.get("example", "").strip(),
            note=request.POST.get("note", "").strip(),
            language=request.POST.get("language", "en"),
        )
        messages.success(request, f"Card '{word}' created!")
        return redirect("card-list")


class CardEditView(LoginRequiredMixin, View):
    template_name = "cards/form.html"

    def get(self, request, pk):
        card = get_object_or_404(Card, pk=pk, user=request.user)
        return render(request, self.template_name, {"card": card})

    def post(self, request, pk):
        card = get_object_or_404(Card, pk=pk, user=request.user)
        card.word = request.POST.get("word", card.word).strip()
        card.translation = request.POST.get("translation", card.translation).strip()
        card.example = request.POST.get("example", "").strip()
        card.note = request.POST.get("note", "").strip()
        card.save()
        messages.success(request, "Card updated!")
        return redirect("card-list")


class CardDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        card = get_object_or_404(Card, pk=pk, user=request.user)
        card.delete()
        messages.success(request, "Card deleted.")
        return redirect("card-list")


class ReviewView(LoginRequiredMixin, View):
    template_name = "cards/review.html"

    def get(self, request):
        card = get_due_cards(request.user).first()
        if not card:
            messages.info(request, "No cards due for review today!")
            return redirect("home")
        audio_url = get_audio_url(card.word, card.language, request.user.id)
        return render(request, self.template_name, {"card": card, "audio_url": audio_url})

    def post(self, request):
        card_id = request.POST.get("card_id")
        quality = int(request.POST.get("quality", 0))
        card = get_object_or_404(Card, pk=card_id, user=request.user)
        card.review(quality)
        return redirect("review")


class ReviewAllView(LoginRequiredMixin, View):
    template_name = "cards/review.html"

    def get(self, request):
        due = get_due_cards(request.user)
        return render(request, self.template_name, {"cards": due, "review_all": True})


class TestView(LoginRequiredMixin, View):
    template_name = "cards/test.html"

    def get(self, request):
        card = get_due_cards(request.user).first()
        if not card:
            messages.info(request, "No cards to test today!")
            return redirect("home")
        # Get 3 other random cards for multiple choice
        others = Card.objects.filter(user=request.user).exclude(pk=card.pk).order_by("?")[:3]
        options = list(others.values_list("translation", flat=True))
        options.append(card.translation)
        import random
        random.shuffle(options)
        audio_url = get_audio_url(card.word, card.language, request.user.id)
        return render(request, self.template_name, {
            "card": card,
            "options": options,
            "audio_url": audio_url,
        })

    def post(self, request):
        card_id = request.POST.get("card_id")
        answer = request.POST.get("answer", "").strip().lower()
        card = get_object_or_404(Card, pk=card_id, user=request.user)
        correct = answer == card.translation.lower()
        quality = 5 if correct else 0
        card.review(quality)
        if correct:
            messages.success(request, f"✅ Correct! '{card.word}' = '{card.translation}'")
        else:
            messages.info(request, f"❌ Wrong! '{card.word}' = '{card.translation}'")
        return redirect("test")


class ProgressView(LoginRequiredMixin, View):
    template_name = "cards/progress.html"

    def get(self, request):
        cards = Card.objects.filter(user=request.user)
        total = cards.count()
        learned = cards.filter(ease__gte=3).count()
        due = get_due_cards(request.user).count()
        beginner = cards.filter(level="beginner").count()
        intermediate = cards.filter(level="intermediate").count()
        advanced = cards.filter(level="advanced").count()
        logs = ReviewLog.objects.filter(user=request.user)[:20]
        return render(request, self.template_name, {
            "total": total,
            "learned": learned,
            "due": due,
            "beginner": beginner,
            "intermediate": intermediate,
            "advanced": advanced,
            "logs": logs,
        })
