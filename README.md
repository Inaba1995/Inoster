# LinguaTrack — Spaced Repetition Flashcard System

LinguaTrack is a Django-based flashcard app for learning foreign words with SM-2 spaced repetition, voice pronunciation (gTTS), and a Telegram bot for on-the-go practice.

## Features

- **Flashcards** — create cards with word, translation, example, notes
- **SM-2 Algorithm** — automated spaced repetition scheduling
- **Voice Pronunciation** — gTTS integration (play on web & via /say in bot)
- **Multiple Choice Tests** — test your knowledge with options
- **Progress Tracking** — stats, levels, review history
- **Telegram Bot** — /today, /test, /progress, /say, /cards
- **Daily Reminders** — Celery-based Telegram notifications

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # edit BOT_TOKEN, DJANGO_SECRET_KEY
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000

### Run the bot

```bash
python -m bot.main
```

### Celery (reminders)

```bash
celery -A config worker -l info
```

## Project Structure

```
linguatrack/
├── manage.py
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── celery.py
├── cards/
│   ├── models.py          # Card, ReviewLog
│   ├── sm2.py             # SM-2 algorithm
│   ├── tts.py             # gTTS audio generation
│   ├── views.py           # Web views
│   ├── tasks.py           # Celery reminder tasks
│   └── templates/cards/
├── users/
│   ├── models.py          # Custom User with telegram_id
│   └── views.py
├── bot/
│   └── main.py            # Telegram bot
└── README.md
```

## Telegram Bot Commands

| Command | Description |
|---|---|
| `/start` | Welcome + link account |
| `/today` | Cards due for review |
| `/test` | Quick multiple-choice test |
| `/progress` | Your stats |
| `/say <word>` | Pronounce a word |
| `/cards` | List your cards |
