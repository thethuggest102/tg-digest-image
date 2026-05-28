"""Send a rendered digest image to a Telegram chat.

Three strategies depending on caption length and whether an image host is
available:

1. **Short caption (≤1024 chars)** — single ``send_photo`` with caption.
2. **Long caption + imgbb URL** — single ``send_message`` whose first
   character is a zero-width-space wrapped in an ``<a>`` tag pointing to
   the uploaded image. Telegram renders the image as a link preview above
   the text, so the result reads as one post with media.
3. **Long caption, no imgbb** — fallback to two messages: ``send_photo``
   without caption, then ``send_message`` with the body.

The function returns the Telegram message_id of the message that carries
the body (so a caller can attach inline buttons via aiogram and look it
up later).
"""
from __future__ import annotations

import logging

from aiogram import Bot
from aiogram.types import BufferedInputFile, InlineKeyboardMarkup

from digest_image.imgbb import upload_to_imgbb

logger = logging.getLogger(__name__)

_CAPTION_LIMIT = 1024
_MESSAGE_LIMIT = 4096


async def send_digest_to_telegram(
    bot: Bot,
    chat_id: int | str,
    image: bytes,
    caption: str,
    *,
    imgbb_api_key: str | None = None,
    reply_markup: InlineKeyboardMarkup | None = None,
) -> int:
    """Send ``image`` + ``caption`` to ``chat_id`` using the best strategy.

    Returns the message_id of the carrier message (where ``reply_markup``,
    if any, ended up attached).
    """
    if len(caption) <= _CAPTION_LIMIT:
        msg = await bot.send_photo(
            chat_id=chat_id,
            photo=BufferedInputFile(image, filename="digest.png"),
            caption=caption or None,
            reply_markup=reply_markup,
        )
        return msg.message_id

    # Long body — try the link-preview trick first.
    if imgbb_api_key:
        image_url = await upload_to_imgbb(image, imgbb_api_key)
        if image_url is not None:
            body = f'<a href="{image_url}">​</a>' + caption
            if len(body) > _MESSAGE_LIMIT:
                body = body[: _MESSAGE_LIMIT - 1] + "…"
            msg = await bot.send_message(
                chat_id=chat_id,
                text=body,
                reply_markup=reply_markup,
                disable_web_page_preview=False,
            )
            return msg.message_id
        logger.warning("imgbb_failed_falling_back_to_two_messages")

    # Fallback — photo first, then body carrying the keyboard.
    await bot.send_photo(
        chat_id=chat_id,
        photo=BufferedInputFile(image, filename="digest.png"),
    )
    text = caption if len(caption) <= _MESSAGE_LIMIT else caption[: _MESSAGE_LIMIT - 1] + "…"
    msg = await bot.send_message(
        chat_id=chat_id,
        text=text,
        reply_markup=reply_markup,
        disable_web_page_preview=True,
    )
    return msg.message_id
