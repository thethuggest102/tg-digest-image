"""Image upload to imgbb.com — bypass Telegram's 1024-char caption limit.

When the post body is longer than the photo-caption limit, ``send_photo``
either truncates or splits across two messages. Trick: upload the PNG to
a public host, embed the URL as a zero-width hyperlink at the start of a
text message, and Telegram renders it as link preview above the text.
Single visual post with full 4096-char body.

Free imgbb tier covers low volume comfortably. Get a key at
https://api.imgbb.com/.
"""
from __future__ import annotations

import logging

import aiohttp

logger = logging.getLogger(__name__)


async def upload_to_imgbb(
    image: bytes, api_key: str, filename: str = "digest.png"
) -> str | None:
    """POST the image to imgbb. Return the public URL on success, else None."""
    if not api_key:
        return None
    timeout = aiohttp.ClientTimeout(total=20)
    url = f"https://api.imgbb.com/1/upload?key={api_key}"
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            form = aiohttp.FormData()
            form.add_field(
                "image", image, filename=filename, content_type="image/png"
            )
            async with session.post(url, data=form) as resp:
                if resp.status != 200:
                    logger.warning("imgbb_upload_bad_status status=%s", resp.status)
                    return None
                body = await resp.json(content_type=None)
                if (
                    isinstance(body, dict)
                    and body.get("success") is True
                    and isinstance(body.get("data"), dict)
                ):
                    img_url = body["data"].get("url") or body["data"].get("display_url")
                    if isinstance(img_url, str):
                        return img_url
                logger.warning("imgbb_upload_bad_body keys=%s", list((body or {}).keys()))
                return None
    except Exception as e:
        logger.warning("imgbb_upload_failed err=%r", e)
        return None
