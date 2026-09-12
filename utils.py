import asyncio
import logging
import aiohttp
import traceback
from datetime import datetime, timedelta, date, time
import pytz
from database.users_db import db
from Script import script
from info import (
    PING_INTERVAL,
    SHORTLINK_API,
    SHORTLINK_URL,
    SHORTLINK_API2,
    SHORTLINK_WEBSITE2,
    URL
)

logger = logging.getLogger(__name__)


class temp:
    ME = None
    BOT = None
    U_NAME = None
    B_NAME = None


async def ping_server():
    while True:
        await asyncio.sleep(PING_INTERVAL)
        try:
            if not URL:
                logger.warning("URL not found in info.py for ping_server")
                continue

            async with aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=10)
            ) as session:
                async with session.get(URL) as resp:
                    logger.info(f"Pinged server: {resp.status}")

        except asyncio.TimeoutError:
            logger.warning("Timeout: Could not ping server!")
        except Exception as e:
            logger.error(f"Exception while pinging server: {e}")
            traceback.print_exc()


def get_size(size: int) -> str:
    units = ["Bytes", "KB", "MB", "GB", "TB", "PB", "EB"]
    size = float(size)
    i = 0
    while size >= 1024.0 and i < len(units) - 1:
        size /= 1024.0
        i += 1
    return f"{size:.2f} {units[i]}"


def humanbytes(size: int) -> str:
    if size is None:
        return "0 B"
    power = 2 ** 10
    n = 0
    power_labels = {0: "B", 1: "KB", 2: "MB", 3: "GB", 4: "TB"}
    while size >= power and n < 4:
        size /= power
        n += 1
    return f"{size:.2f} {power_labels[n]}"


def get_readable_time(seconds: int) -> str:
    if not seconds:
        return "0s"

    time_list = []
    time_suffix = ["s", "m", "h", " days"]
    count = 0
    while count < 4:
        count += 1
        if count < 3:
            seconds, result = divmod(seconds, 60)
        elif count == 3:
            seconds, result = divmod(seconds, 60)
        else:
            seconds, result = divmod(seconds, 24)
        if seconds == 0 and result == 0:
            break
        time_list.append(f"{int(result)}{time_suffix[count - 1]}")
    time_list.reverse()
    return ": ".join(time_list)


SHORT_URL_KEYS = (
    "shorten_url",
    "shortenedUrl",
    "shortened_url",
    "shortlink",
    "short_link",
    "short_url",
    "short",
    "link",
    "url",
)


def _extract_short_url(data):
    """
    Universal extractor for common URL shortener API responses.

    Supported formats:
      {"status":"success","result":{"shorten_url":"https://..."}}
      {"status":"success","shortenedUrl":"https://..."}
      {"status":"success","shortlink":"https://..."}
      {"shortenedUrl":"https://..."}
      {"short_url":"https://..."}
      {"link":"https://..."}
      {"url":"https://..."}
      "https://..."  (plain text)
    """
    if isinstance(data, str):
        stripped = data.strip()
        if stripped.startswith("http"):
            return stripped
        return None

    if not isinstance(data, dict):
        return None

    status = str(data.get("status", "")).lower()
    if status and status not in ("success", "ok", "true", "1"):
        return None

    result = data.get("result")

    candidates = []

    if isinstance(result, dict):
        for key in SHORT_URL_KEYS:
            value = result.get(key)
            if isinstance(value, str):
                candidates.append(value)

    elif isinstance(result, str) and result.startswith("http"):
        candidates.append(result)

    for key in SHORT_URL_KEYS:
        value = data.get(key)
        if isinstance(value, str):
            candidates.append(value)

    for candidate in candidates:
        candidate = candidate.strip()
        if _is_valid_short_url(candidate):
            return candidate

    return None


RAW_API_TOKENS = (
    "/api?",
    "/api/",
    "/st?",
    "/shortlink?",
    "/shorten?",
    "api=",
    "&url=",
    "?url=",
    "format=json",
    "alias=",
)


def _is_valid_short_url(url: str) -> bool:
    if not url or not isinstance(url, str):
        return False

    url = url.strip()

    if not url.startswith("http"):
        return False

    lower = url.lower()

    for token in RAW_API_TOKENS:
        if token in lower:
            return False

    if "telegram.me" in lower or "t.me/" in lower:
        return False

    return True


def _normalize_site(site: str) -> str:
    site = site.strip().rstrip("/")
    if site.startswith("http://") or site.startswith("https://"):
        site = site.split("://", 1)[1]
    return site


def _build_endpoints(site: str):
    site = _normalize_site(site)
    return [
        f"https://{site}/api",
        f"https://{site}/st",
        f"https://{site}/api/shorten",
        f"https://{site}/shorten",
    ]


def _build_param_variants(api: str, long_url: str):
    return [
        {"api": api, "url": long_url, "type": "1", "format": "json"},
        {"api": api, "url": long_url, "format": "json"},
        {"api": api, "url": long_url},
        {"api": api, "link": long_url, "format": "json"},
        {"api": api, "link": long_url},
        {"token": api, "url": long_url, "format": "json"},
        {"token": api, "link": long_url, "format": "json"},
        {"key": api, "url": long_url, "format": "json"},
    ]


async def _try_request(session, endpoint, params):
    try:
        async with session.get(
            endpoint, params=params, ssl=False
        ) as resp:
            text = await resp.text()

            data = None
            try:
                data = await resp.json(content_type=None)
            except Exception:
                stripped = text.strip()
                if stripped.startswith("http"):
                    data = stripped

            short_url = _extract_short_url(data)

            if short_url:
                logger.info(
                    f"Shortened via {endpoint} "
                    f"params={list(params.keys())} → {short_url}"
                )
                return short_url

            logger.debug(
                f"No valid URL from {endpoint}: {str(data)[:150]}"
            )

    except asyncio.TimeoutError:
        logger.debug(f"Timeout on {endpoint}")
    except Exception as e:
        logger.debug(f"Exception on {endpoint}: {e}")

    return None


async def _shorten_with_api(long_url, api, site):
    if not api or not site:
        logger.error("Shortener credentials missing")
        return None

    endpoints = _build_endpoints(site)
    param_variants = _build_param_variants(api, long_url)

    timeout = aiohttp.ClientTimeout(total=10)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        for endpoint in endpoints:
            for params in param_variants:
                result = await _try_request(session, endpoint, params)
                if result:
                    return result

    logger.error(f"All shortener attempts failed for site={site}")
    return None


async def get_shortlink(link):
    api = SHORTLINK_API
    site = SHORTLINK_URL

    if not link.startswith("https"):
        link = link.replace("http", "https", 1)

    short_url = await _shorten_with_api(link, api, site)

    if short_url:
        return short_url

    logger.error("get_shortlink failed")
    return link


async def get_shortlink_av(url, is_second_shortener=False):
    if is_second_shortener:
        api = SHORTLINK_API2
        site = SHORTLINK_WEBSITE2
    else:
        api = SHORTLINK_API
        site = SHORTLINK_URL

    short_url = await _shorten_with_api(url, api, site)

    if short_url:
        return short_url

    logger.error("get_shortlink_av failed")
    return url


async def auto_delete_message(message, dlt_msg):
    await asyncio.sleep(600)
    try:
        await dlt_msg.delete()
        await message.delete()
    except Exception:
        pass
