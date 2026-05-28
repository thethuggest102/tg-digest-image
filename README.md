# tg-digest-image

Render a branded weekly-digest image (1080×1080 PNG) from an SVG/Jinja2
template and post it to a Telegram channel — with a link-preview trick so
the photo + long caption survive Telegram's 1024-char caption limit.

The image was originally built for a Telegram channel that publishes job
vacancies in iGaming / FinTech (terminal-style aesthetic, monospace,
green-on-dark). The template is just an SVG with Jinja2 placeholders; swap
it for your brand and the rest of the code is reusable as-is.

![reference](reference/digest_example.png)

## How it works

```
SVG template (Jinja2)  ─┐
                        ├──► cairosvg ──► PNG bytes ──► Telegram
data dict (vacancies)  ─┘                            └──► imgbb (optional)
```

Three send strategies, picked automatically by `send_digest_to_telegram`:

| Body length | Image host | Result                                              |
|---|---|---|
| ≤ 1024 chars | n/a | single `send_photo` with caption                    |
| > 1024 chars | imgbb key set | single `send_message` with image as link preview    |
| > 1024 chars | no imgbb | fallback: `send_photo` + separate `send_message`    |

The link-preview path uses a zero-width-space inside an invisible `<a href>` tag — Telegram clients expand the link to a media card above the text, and the result reads as one post with embedded media.

## Install

System deps (Debian/Ubuntu):

```bash
sudo apt install -y libcairo2 libpango-1.0-0 libpangocairo-1.0-0 \
                    libgdk-pixbuf-2.0-0 libffi8 shared-mime-info \
                    fonts-dejavu-core
```

macOS:

```bash
brew install cairo pango
```

Project deps via [uv](https://docs.astral.sh/uv/):

```bash
uv sync
```

## Quick demo

```bash
cp .env.example .env
# edit .env: TG_BOT_TOKEN, CHAT_ID, optionally IMGBB_API_KEY
uv run python examples/send_example.py
```

You'll get a 1080×1080 digest card in the chat, with the mock list of AI roles.

## Library API

```python
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from digest_image import render_weekly_digest, send_digest_to_telegram

image = render_weekly_digest(
    week_number=22,
    date_range="22.05 — 28.05",
    vacancies=[
        {"title": "PSP Manager", "meta": "Limassol · €3K · iGaming"},
        {"title": "Head of Affiliates", "meta": "Malta · €5K—7K · iGaming"},
        # … up to 5 entries shown on the image
    ],
    total_offers=18,                     # total count rendered in footer
    handle="@vacancy_igaming",           # CTA tail
)  # → PNG bytes (1080×1080)

bot = Bot(token=..., default=DefaultBotProperties(parse_mode=ParseMode.HTML))
await send_digest_to_telegram(
    bot=bot,
    chat_id=...,
    image=image,
    caption="<b>📊 Дайджест недели</b>\n…",
    imgbb_api_key="optional",
)
```

## Layout / style

`digest_image/templates/digest.svg` — single Jinja2 template, plain SVG.
Tweak colours, fonts, corner markers, footer wording without touching
Python.

Variables exposed to the template:

- `week_number: int` — for the top-right `$ DIGEST.SH --WEEK=NN`
- `date_range: str` — subline date range
- `vacancies: list[dict]` — `{title, meta}` rows (template clips at 5)
- `total_offers: int` — footer total
- `handle: str` — CTA handle

## Docker

```bash
docker build -t tg-digest-image .
docker run --rm --env-file .env tg-digest-image
```

## Why imgbb (and why is the link-preview trick worth it)

Telegram's `send_photo` caption is capped at 1024 characters. A reasonable
weekly-digest caption (intro + 10–15 bullet items + CTA + hashtags) easily
clears 2000. The native workaround is "photo + reply with text", but that
splits the post into two messages — clumsy for channels.

Uploading the image to imgbb and embedding it as a link preview keeps the
whole thing one Telegram message with media at the top. Free tier covers
typical channel volume (≤1 digest/week).

If imgbb is rate-limited or unset, the sender falls back to the
two-message flow automatically.

## License

MIT.
