"""
hooks.py — 29 proven viral hook templates + full script generator.
Works instantaneously offline with no AI model required.
"""
import random
import re
from typing import List, Dict

# ─── Hook Templates (Attention-Grabbing Opening Lines) ───────────────────────
HOOKS: List[str] = [
    # CURIOSITY
    "{count} facts about {topic} that nobody talks about.",
    "I spent {years} years studying {topic}. Here is what I learned.",
    "Here are {count} things you probably got wrong about {topic}.",
    "Before watching this video, you knew nothing about {topic}.",
    "{count} massive mistakes everyone makes with {topic}.",
    # PAIN POINT
    "If you are not seeing results with {topic}, this is why.",
    "Why does {topic} feel so exhausting? Here is the real reason.",
    "Still stuck with {topic}? Watch this before you quit.",
    "Ninety percent of people who fail at {topic} miss this one thing.",
    "If you keep making these {count} mistakes, you will never master {topic}.",
    # NUMBERS / LISTS
    "{count} tips for {topic}. Even one of them can change everything.",
    "Just {count} minutes a day. That is all it takes to stand out in {topic}.",
    "Master {topic} in {count} simple steps.",
    "{count} essential tools for {topic}. Every single one is free.",
    "These {count} habits will completely transform your {topic}.",
    # CONTRAST
    "Top performers use {topic} like this. Everyone else does it wrong.",
    "Experts are doing this with {topic}. What are you doing?",
    "People pay thousands to learn {topic}. You can get it here for free.",
    "What took me {years} years to learn about {topic}, you will learn in {count} minutes.",
    "Amateurs run away from {topic}. Professionals profit from it.",
    # STORY
    "{years} years ago, I knew nothing about {topic}. Look at where I am now.",
    "One day, while working on {topic}, I discovered something that changed everything.",
    "I ignored this until someone told me '{topic} does not work'.",
    "Everyone told me '{topic} is dead'. They were completely wrong.",
    "{topic} almost ruined me. Instead, it changed my life.",
    # CONTRARIAN
    "Everything you were taught about {topic} is wrong.",
    "After this video, you will never look at {topic} the same way again.",
    "Almost everyone giving advice on {topic} is misleading you.",
    "If {topic} were that easy, everyone would do it. Here is the secret:",
]

# ─── Body Templates (Follow-up Script After the Hook) ────────────────────────
# Each template provides 3-5 sentences that naturally expand the hook.
BODY_TEMPLATES: List[str] = [
    (
        "Most people wait {years} years before starting {topic} because they do not know where to begin. "
        "But the truth is, once you know the right first step, it is much simpler than you think. "
        "Today I am breaking it down for you. Pay close attention."
    ),
    (
        "There are {count} different methods in {topic}. "
        "Yet only {small_count} of them actually work. "
        "The rest just waste your time and energy. "
        "In this video, I am showing you only what gets results."
    ),
    (
        "I used to be in the exact same position you are right now. "
        "I felt lost with {topic} and listened to the wrong advice. "
        "Until I finally discovered this. "
        "Focus for the next few seconds because most people never share this for free."
    ),
    (
        "Research shows that people who succeed at {topic} share {count} core habits. "
        "You do not need massive time or money to adopt them. "
        "You just need the right blueprint. Let us jump right in."
    ),
    (
        "I have worked on {topic} for {years} years. "
        "During that time, I watched hundreds of people repeat the same mistakes over and over. "
        "If you knew these pitfalls earlier, you would be in a completely different place today. "
        "Let us break that cycle right now."
    ),
    (
        "I will keep this short and sharp because your time matters. "
        "There are {count} things you need to know about {topic}. "
        "People who learn these {count} principles end up miles ahead in {years} years. "
        "Listen closely."
    ),
    (
        "People think {topic} is complicated. It is not. "
        "Some people want it to look hard because if you realized how simple it is, you would not need them. "
        "Here is the actual truth."
    ),
]


# ─── Helpers ─────────────────────────────────────────────────────────────────
def _extract_keywords(transcript: str, n: int = 2) -> List[str]:
    stop = {
        "the", "and", "for", "that", "this", "with", "you", "your", "are", "was",
        "were", "have", "has", "had", "not", "but", "what", "all", "can", "from",
        "just", "they", "will", "would", "there", "their", "about", "which", "when",
        "make", "like", "time", "more", "very", "also", "into", "than", "then",
    }
    words = re.findall(r"\b[a-zA-Z]{4,}\b", transcript.lower())
    freq: Dict[str, int] = {}
    for w in words:
        if w not in stop:
            freq[w] = freq.get(w, 0) + 1
    return sorted(freq, key=freq.get, reverse=True)[:n]  # type: ignore


def _fill(template: str, topic: str) -> str:
    count = random.choice([3, 5, 7, 10, 12, 15])
    small_count = random.choice([2, 3])
    years = random.choice([3, 5, 7, 10])
    return (
        template
        .replace("{topic}", topic)
        .replace("{small_count}", str(small_count))
        .replace("{count}", str(count))
        .replace("{years}", str(years))
    )


# ─── Main API ────────────────────────────────────────────────────────────────
def generate_scripts(
    topic: str,
    transcript: str = "",
    count: int = 5,
) -> List[Dict[str, str]]:
    """
    Generates complete voiceover scripts.

    Each item contains:
      - "hook"   : Attention-grabbing opening line
      - "body"   : Supporting body text (3-5 sentences)
      - "script" : Combined Hook + Body ready for TTS

    Returns: [{"hook": str, "body": str, "script": str}, ...]
    """
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")

    resolved_topic = topic.strip()
    if transcript and len(transcript) > 50:
        kws = _extract_keywords(transcript)
        if kws:
            resolved_topic = f"{resolved_topic} ({', '.join(kws)})"

    hook_pool = random.sample(HOOKS, min(count, len(HOOKS)))
    body_pool = random.choices(BODY_TEMPLATES, k=count)

    results = []
    for hook_tmpl, body_tmpl in zip(hook_pool, body_pool):
        hook = _fill(hook_tmpl, resolved_topic)
        body = _fill(body_tmpl, resolved_topic)
        script = f"{hook}\n\n{body}"
        results.append({"hook": hook, "body": body, "script": script})

    return results


# Backward-compatibility helper
def generate_hooks(topic: str, transcript: str = "", count: int = 5) -> List[str]:
    return [s["hook"] for s in generate_scripts(topic, transcript, count)]
