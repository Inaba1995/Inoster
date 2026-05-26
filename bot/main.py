import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

import django
django.setup()

import asyncio
import logging
from datetime import date

from aiogram import Bot, Dispatcher, types
from aiogram.client.default import DefaultBotProperties
from aiogram.filters import Command
from aiogram.enums import ParseMode
from django.conf import settings

from users.models import User as AppUser
from cards.models import Card
from cards.sm2 import sm2_review, get_due_cards
from cards.tts import get_audio_url

logger = logging.getLogger(__name__)

bot = Bot(token=settings.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


def get_app_user(telegram_id: int):
    return AppUser.objects.filter(telegram_id=telegram_id).first()


# ── Handlers ──────────────────────────────────────────────────────────

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user = get_app_user(message.from_user.id)
    if user:
        await message.answer(
            f"Welcome back, {user.username}! 📚\n\n"
            "Commands:\n"
            "/today — Cards due for review\n"
            "/test — Quick multiple-choice test\n"
            "/progress — Your stats\n"
            "/say <word> — Pronounce a word\n"
            "/cards — Your card list\n"
            "/help — This message"
        )
    else:
        await message.answer(
            "📚 <b>LinguaTrack Bot</b>\n\n"
            "You don't have an account linked yet.\n"
            "1. Register at the web app\n"
            "2. Go to Profile and enter your Telegram ID\n"
            "3. Then come back here!\n\n"
            "Your Telegram ID: <code>{}</code>".format(message.from_user.id)
        )


@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    await cmd_start(message)


@dp.message(Command("today"))
async def cmd_today(message: types.Message):
    user = get_app_user(message.from_user.id)
    if not user:
        await message.answer("Please link your account first (use /start).")
        return

    cards = get_due_cards(user)[:10]
    if not cards:
        await message.answer("No cards due today! 🎉")
        return

    for card in cards:
        text = f"<b>{card.word}</b> — {card.translation}\nInterval: {card.interval}d | Level: {card.get_level_display()}"
        markup = types.InlineKeyboardMarkup(inline_keyboard=[
            [
                types.InlineKeyboardButton(text="✅ Known", callback_data=f"review_{card.id}_5"),
                types.InlineKeyboardButton(text="❌ Unknown", callback_data=f"review_{card.id}_0"),
            ]
        ])
        await message.answer(text, reply_markup=markup)


@dp.message(Command("test"))
async def cmd_test(message: types.Message):
    user = get_app_user(message.from_user.id)
    if not user:
        await message.answer("Please link your account first.")
        return

    card = get_due_cards(user).first()
    if not card:
        await message.answer("No cards to test! All done.")
        return

    others = Card.objects.filter(user=user).exclude(pk=card.pk).order_by("?")[:3]
    options = list(others.values_list("translation", flat=True))
    options.append(card.translation)
    import random
    random.shuffle(options)

    markup = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text=opt, callback_data=f"test_{card.id}_{opt}")]
        for opt in options
    ])
    await message.answer(f"Translate: <b>{card.word}</b>", reply_markup=markup)


@dp.message(Command("progress"))
async def cmd_progress(message: types.Message):
    user = get_app_user(message.from_user.id)
    if not user:
        await message.answer("Please link your account first.")
        return

    total = user.total_cards
    learned = user.learned_cards
    due = get_due_cards(user).count()
    await message.answer(
        f"📊 <b>Your Progress</b>\n\n"
        f"Total cards: {total}\n"
        f"Learned: {learned}\n"
        f"Due today: {due}\n"
        f"Progress: {int(learned / total * 100) if total else 0}%"
    )


@dp.message(Command("say"))
async def cmd_say(message: types.Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.answer("Usage: /say <word>\ne.g. /say hello")
        return

    word = args[1].strip()
    user = get_app_user(message.from_user.id)
    user_id = user.id if user else 0
    audio_url = get_audio_url(word, "en", user_id)

    # Send audio file from local path
    from django.conf import settings as dj_settings
    import os as _os
    abs_path = _os.path.join(dj_settings.MEDIA_ROOT, audio_url.replace(dj_settings.MEDIA_URL, ""))
    if _os.path.exists(abs_path):
        with open(abs_path, "rb") as f:
            await message.answer_audio(types.BufferedInputFile(f.read(), filename=f"{word}.mp3"))
    else:
        await message.answer("Could not generate audio.")


@dp.message(Command("cards"))
async def cmd_cards(message: types.Message):
    user = get_app_user(message.from_user.id)
    if not user:
        await message.answer("Please link your account first.")
        return

    cards = Card.objects.filter(user=user)[:20]
    if not cards:
        await message.answer("No cards yet. Add some on the web app!")
        return

    text = "📚 <b>Your Cards</b>\n\n" + "\n".join(
        f"• {c.word} — {c.translation} [{c.get_level_display()}]"
        for c in cards
    )
    await message.answer(text[:4000])


# ── Callbacks ──────────────────────────────────────────────────────────

@dp.callback_query(lambda c: c.data.startswith("review_"))
async def handle_review(callback: types.CallbackQuery):
    _, card_id, quality = callback.data.split("_")
    card = Card.objects.get(pk=int(card_id))
    card.review(int(quality))
    await callback.message.edit_text(
        f"{'✅' if int(quality) >= 3 else '❌'} Reviewed: <b>{card.word}</b> → {card.translation}\n"
        f"Next review: {card.next_review} | Interval: {card.interval}d"
    )
    await callback.answer()


@dp.callback_query(lambda c: c.data.startswith("test_"))
async def handle_test(callback: types.CallbackQuery):
    _, card_id, answer = callback.data.split("_", 2)
    card = Card.objects.get(pk=int(card_id))
    correct = answer == card.translation
    quality = 5 if correct else 0
    card.review(quality)
    feedback = "✅ Correct!" if correct else f"❌ Wrong! Correct: {card.translation}"
    await callback.message.edit_text(f"{feedback}\n<b>{card.word}</b>")
    await callback.answer()


# ── Helper to send messages from Celery ───────────────────────────────

def send_telegram_message(chat_id: int, text: str):
    async def _send():
        await bot.send_message(chat_id, text)
    loop = asyncio.new_event_loop()
    loop.run_until_complete(_send())
    loop.close()


# ── Entry point ────────────────────────────────────────────────────────

def run_bot():
    logger.info("Starting LinguaTrack Telegram bot in polling mode...")
    dp.run_polling(bot)


if __name__ == "__main__":
    run_bot()
