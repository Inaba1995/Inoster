"""
SM-2 Spaced Repetition Algorithm

Based on the SuperMemo SM-2 algorithm by Piotr Wozniak.
Quality scale:
  5 - perfect response
  4 - correct after hesitation
  3 - correct with serious difficulty
  2 - incorrect; correct answer seemed easy to recall
  1 - incorrect; correct answer remembered upon seeing it
  0 - complete blackout
"""

from datetime import date, timedelta


def sm2_review(card, quality: int) -> dict:
    if quality < 0 or quality > 5:
        raise ValueError("Quality must be between 0 and 5")

    ease = card.ease
    interval = card.interval
    repetitions = card.repetitions

    if quality >= 3:
        # Correct response
        if repetitions == 0:
            interval = 1
        elif repetitions == 1:
            interval = 6
        else:
            interval = round(interval * ease)

        repetitions += 1
    else:
        # Incorrect response — reset
        repetitions = 0
        interval = 1

    # Update ease factor
    ease = ease + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    if ease < 1.3:
        ease = 1.3

    next_review = date.today() + timedelta(days=interval)

    # Determine level based on interval
    level = card.level
    if interval >= 21:
        level = "advanced"
    elif interval >= 7:
        level = "intermediate"
    else:
        level = "beginner"

    return {
        "ease": round(ease, 2),
        "interval": interval,
        "repetitions": repetitions,
        "next_review": next_review,
        "level": level,
    }


def get_due_cards(user):
    return user.card_set.filter(next_review__lte=date.today()).order_by("next_review")
