"""End-to-end demo: render a mock weekly digest and post it to Telegram.

Set TG_BOT_TOKEN, CHAT_ID, and (optionally) IMGBB_API_KEY in your shell
or in a `.env` file (see `.env.example`), then:

    uv run python examples/send_example.py
"""
from __future__ import annotations

import asyncio
import os

from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from dotenv import load_dotenv

from digest_image import render_weekly_digest, send_digest_to_telegram

CAPTION = (
    "🤖 <b>AI-native вакансии недели</b>\n\n"
    "Рынок открывает новый класс ролей — AI Engineer, AI Product, AI Enablement. "
    "Компании ищут не «по профессии», а людей, которые усиливают свою функцию "
    "через LLM, агентов и автоматизацию.\n\n"
    "Подборка из 16 актуальных позиций ниже.\n\n"
    "💻 <b>Разработка</b>\n"
    "• AI Engineer — XPN Network · Ruby Labs · Improvado\n"
    "• Head of AI Engineering — Banco Plata\n"
    "• AI Security Specialist — Plata Card\n\n"
    "🎨 <b>Креатив и контент</b>\n"
    "• AI Creative Copywriter — Gomining\n"
    "• AI Product Analyst — MEDvidi\n\n"
    "📩 Подробности и отклики — @vacancy_igaming\n\n"
    "#работа #вакансии #ai #ainative #remote"
)


async def main() -> None:
    load_dotenv()
    token = os.environ["TG_BOT_TOKEN"]
    chat_id_raw = os.environ["CHAT_ID"]
    chat_id: int | str = (
        int(chat_id_raw)
        if chat_id_raw.lstrip("-").isdigit()
        else chat_id_raw
    )
    imgbb_key = os.environ.get("IMGBB_API_KEY") or None

    image = render_weekly_digest(
        week_number=22,
        date_range="22.05 — 28.05",
        vacancies=[
            {"title": "AI Engineer", "meta": "XPN / Improvado · Tech"},
            {"title": "Head of AI Eng", "meta": "Banco Plata · FinTech"},
            {"title": "AI Catalyst", "meta": "Muse Group · Product"},
            {"title": "AI-First Product Eng", "meta": "TaxDome · SaaS"},
            {"title": "AI Creative Copywriter", "meta": "Gomining · Crypto"},
        ],
        total_offers=16,
        handle="@vacancy_igaming",
    )

    bot = Bot(
        token=token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    try:
        msg_id = await send_digest_to_telegram(
            bot=bot,
            chat_id=chat_id,
            image=image,
            caption=CAPTION,
            imgbb_api_key=imgbb_key,
        )
        print(f"sent message_id={msg_id}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
