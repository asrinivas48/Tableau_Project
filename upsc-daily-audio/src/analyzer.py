from __future__ import annotations

from openai import OpenAI

from .config import Settings
from .news_fetcher import NewsItem, today_label


PRELIMS_FOCUS = """
Focus only on UPSC Civil Services Prelims Paper 1:
- Polity and governance
- Economy and schemes
- Environment and ecology
- Science and technology
- Geography-linked news
- International relations
- Art and culture
- Government reports, bills, committees, appointments
Skip sports, gossip, and repetitive political noise unless exam-relevant.
"""


def _build_rule_based_script(items: list[NewsItem], target_minutes: int) -> str:
    grouped: dict[str, list[NewsItem]] = {}
    for item in items:
        grouped.setdefault(item.category, []).append(item)

    intro = (
        f"Good morning. This is your UPSC Prelims daily newspaper analysis for {today_label()}. "
        f"This episode is designed for about {target_minutes} minutes of listening while you work. "
        "Listen for facts, institutions, schemes, locations, and policy keywords that can appear in MCQs."
    )
    sections: list[str] = [intro]

    for category, category_items in grouped.items():
        sections.append(f"Section: {category}.")
        for item in category_items[:5]:
            summary = item.summary if item.summary else "No detailed summary available."
            sections.append(
                f"{item.title}. {summary} "
                "Prelims angle: note the key institution, policy name, location, or constitutional keyword."
            )

    outro = (
        "Revision tip for today: pick five facts from this episode and convert them into MCQ-style questions. "
        "Example: Which ministry launched this scheme? In which state did this event happen? "
        "Which article or body is associated with this policy? "
        "Tomorrow's episode will continue with fresh current affairs. All the best."
    )
    sections.append(outro)
    return "\n\n".join(sections)


def build_analysis_script(items: list[NewsItem], settings: Settings) -> str:
    if not items:
        return (
            f"Good morning. This is your UPSC Prelims daily newspaper analysis for {today_label()}. "
            "No major headlines were fetched today. Please check your internet connection or source feeds, "
            "and review yesterday's notes and MCQs instead."
        )

    if settings.openai_api_key:
        return _build_llm_script(items, settings)
    return _build_rule_based_script(items, settings.target_minutes)


def _build_llm_script(items: list[NewsItem], settings: Settings) -> str:
    from .news_fetcher import format_news_for_prompt

    client = OpenAI(api_key=settings.openai_api_key)
    news_blob = format_news_for_prompt(items)
    prompt = f"""
Create a listenable UPSC Prelims newspaper analysis script for {today_label()}.

Requirements:
- Target length: about {settings.target_minutes} minutes when read aloud.
- Tone: clear, calm, podcast-style, no markdown, no bullet symbols.
- Structure: short intro, section-wise analysis, quick revision recap at the end.
- For each important story: what happened, why it matters, and one Prelims MCQ angle.
- Language: {"Hindi" if settings.language.lower().startswith("hi") else "Indian English"}.
{PRELIMS_FOCUS}

Source headlines:
{news_blob}
"""
    response = client.chat.completions.create(
        model=settings.openai_model,
        messages=[
            {
                "role": "system",
                "content": "You are an expert UPSC Prelims mentor creating daily current affairs audio scripts.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.4,
    )
    content = response.choices[0].message.content or ""
    return content.strip()
