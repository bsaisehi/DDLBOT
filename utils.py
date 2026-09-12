import asyncio
import logging
import aiohttp
import traceback
import random
import string
import urllib.parse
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
                    logging.info(f"Pinged server: {resp.status}")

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


def _extract_short_url(data):
    """
    Extract short URL from various shrtfly/shrtslug response formats.
    """
    if not isinstance(data, dict):
        return None

    if data.get("status") != "success":
        return None

    result = data.get("result")

    if isinstance(result, dict):
        for key in ("shorten_url", "shortenedUrl", "shortlink", "short_url", "url"):
            value = result.get(key)
            if value and isinstance(value, str):
                return value

    if isinstance(result, str):
        if result.startswith("http"):
            return result

    for key in ("shorten_url", "shortenedUrl", "shortlink", "short_url"):
        value = data.get(key)
        if value and isinstance(value, str):
            return value

    return None


def _is_valid_short_url(url: str) -> bool:
    """
    Reject raw API URLs that leak the token.
    """
    if not url or not isinstance(url, str):
        return False
    if not url.startswith("http"):
        return False
    if "api=" in url:
        return False
    if "&url=" in url:
        return False
    if "format=json" in url:
        return False
    return True


async def _shorten_with_api(long_url, api, site):
    """
    Direct call to shrtfly.com / shrtslug.biz compatible endpoint.
    """
    if not api or not site:
        logger.error("Shortener credentials missing")
        return None

    site = site.strip().rstrip("/")
    if site.startswith("http://") or site.startswith("https://"):
        site = site.split("://", 1)[1]

    api_url = f"https://{site}/api"
    encoded_url = urllib.parse.quote(long_url, safe="")

    params = {
        "api": api,
        "url": encoded_url,
        "type": "1",
        "format": "json",
    }

    try:
        async with aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=15)
        ) as session:
            async with session.get(api_url, params=params, ssl=False) as resp:
                text = await resp.text()
                try:
                    data = await resp.json(content_type=None)
                except Exception:
                    logger.error(f"Shortener non-JSON response: {text[:200]}")
                    return None

                short_url = _extract_short_url(data)

                if short_url and _is_valid_short_url(short_url):
                    return short_url

                logger.error(f"Shortener invalid/raw response: {data}")

    except Exception as e:
        logger.error(f"Shortener exception: {e}")

    return None


async def get_shortlink(link):
    """
    Legacy manual shortener used by older code paths.
    """
    api = SHORTLINK_API
    site = SHORTLINK_URL

    if not link.startswith("https"):
        link = link.replace("http", "https", 1)

    short_url = await _shorten_with_api(link, api, site)

    if short_url:
        return short_url

    logger.error("get_shortlink failed, returning original URL")
    return link


async def get_shortlink_av(url, is_second_shortener=False):
    """
    Primary shortener used by verification flow.
    Returns a clean short URL like https://shrtslug.biz/95mHD
    Falls back to the original URL if shortener fails.
    """
    if is_second_shortener:
        api = SHORTLINK_API2
        site = SHORTLINK_WEBSITE2
    else:
        api = SHORTLINK_API
        site = SHORTLINK_URL

    short_url = await _shorten_with_api(url, api, site)

    if short_url:
        return short_url

    logger.error("get_shortlink_av failed, returning original URL")
    return url


async def auto_delete_message(message, dlt_msg):
    await asyncio.sleep(600)
    try:
        await dlt_msg.delete()
        await message.delete()
    except Exception:
        pass
