"""
Hook ideas — template-based, so it's 100% free (no AI API needed).
Edit/add templates freely; {t} is replaced by the topic.
"""
import hashlib

from .scoring import Topic
from .textutil import short_topic

FIN = [
    "This affects your money this week: {t}. Here's what it means in 30 seconds.",
    "Everyone's talking about this — {t}. Here's what nobody is explaining.",
    "If you have a paycheck, a 401(k), or any debt, watch this: {t}.",
    "Follow the money: {t}.",
    "Before you spend another dollar, look at this: {t}.",
    "This headline sounds boring, but it could cost you: {t}.",
]

HOOKS = {
    "markets": FIN + ["Wall Street doesn't want you to notice this: {t}."],
    "billionaires": ["Where does the money actually come from? {t}.", "Follow the money: {t}.",
                     "The number sounds fake, but it's real: {t}.", "Here's what the headlines leave out: {t}."],
    "personal_finance": FIN,
    "economy": FIN + ["This is why your bills keep going up: {t}."],
    "psychology": [
        "There's a psychological reason this is happening — {t}. And it says a lot about you.",
        "Your brain is tricking you right now. {t} — here's how.",
        "Psychologists noticed something strange: {t}.",
        "If this sounds like you, you need to hear this: {t}.",
        "Most people never realize this about themselves: {t}.",
        "This is why you can't stop doing it — {t}.",
    ],
    "facts": [
        "This sounds fake, but it's 100% true: {t}.",
        "Your teacher never told you this: {t}.",
        "Wait until you hear this — {t}.",
        "I bet you didn't know: {t}.",
        "Scientists still can't fully explain this: {t}.",
        "This will change how you see the world: {t}.",
    ],
    "finance": [
        "This affects your money this week: {t}. Here's what it means in 30 seconds.",
        "Everyone's talking about this — {t}. Here's what nobody is explaining.",
        "If you have a paycheck, a 401(k), or any debt, watch this: {t}.",
        "Rich people already know this: {t}.",
        "Before you spend another dollar, look at this: {t}.",
        "This headline sounds boring, but it could cost you: {t}.",
    ],
}

# Used when the title already reads like a question ("Why ...", "How ...", "What ...", or ends in "?")
QUESTION_HOOKS = [
    "Ever wondered {t}? The answer isn't what you think.",
    "Nobody explains {t} — so here it is in 60 seconds.",
    "Here's {t}, and it's not what most people think.",
]
QUESTION_WORDS = ("why", "how", "what")

ANGLES = {
    "markets": "What happened (with the real number) → why it happened → who it affects → what a normal person can learn. Add 'not financial advice'.",
    "billionaires": "Follow the money: where the wealth really comes from, the number in context, the lesson for a normal person. No personal attacks.",
    "personal_finance": "The trap → the real cost in dollars → the fix the viewer can do today. Add 'not financial advice'.",
    "economy": "What changed → how it hits the viewer's wallet → what to do this month. Add 'not financial advice'.",
    "psychology": "Name the effect, show a relatable 3-second example, explain why the brain does it, end with one practical tip.",
    "facts": "Open on the most surprising claim, give the proof/source on screen, end with a 'bonus fact' to drive rewatches.",
    "finance": "What happened → who it affects (renters, savers, investors) → one action viewers can take today. Add 'not financial advice'.",
}


def _pick(options: list[str], seed: str, offset: int = 0) -> str:
    h = int(hashlib.md5(seed.encode()).hexdigest(), 16)
    return options[(h + offset) % len(options)]


def add_hooks(topic: Topic) -> None:
    t = short_topic(topic.title)
    pool = HOOKS.get(topic.niche, FIN)
    first = t.split()[0].lower() if t.split() else ""
    if first in QUESTION_WORDS:
        t_q = first + t[len(first):]          # "Why your brain…" -> "why your brain…"
        topic.hook = _pick(QUESTION_HOOKS, topic.title).format(t=t_q)
        topic.alt_hook = _pick(pool, topic.title).format(t=t)
    elif topic.title.rstrip().endswith("?"):
        topic.hook = f"{t}? Most people get this wrong."
        topic.alt_hook = _pick(pool, topic.title).format(t=t)
    else:
        topic.hook = _pick(pool, topic.title).format(t=t)
        topic.alt_hook = _pick(pool, topic.title, offset=3).format(t=t)
    topic.angle = ANGLES.get(topic.niche, "")
