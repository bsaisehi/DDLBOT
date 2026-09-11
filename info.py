import re
import os
from os import environ, getenv
from Script import script


# =========================================================
# 🛠️ HELPER FUNCTIONS
# =========================================================

def is_enabled(value, default):
    """
    Convert environment string values to boolean.

    Supported TRUE:
        true, yes, 1, on

    Supported FALSE:
        false, no, 0, off
    """
    if value is None:
        return default

    value = str(value).strip().lower()

    if value in ["true", "yes", "1", "on"]:
        return True

    if value in ["false", "no", "0", "off"]:
        return False

    return default


# =========================================================
# 🤖 BOT INFO & CREDENTIALS
# =========================================================

SESSION = environ.get(
    "SESSION",
    "VoidXDevsBot"
)

API_ID = int(
    environ.get(
        "API_ID",
        "12000656"
    )
)

API_HASH = environ.get(
    "API_HASH",
    "d927c13beaaf5110f2c071273"
)

BOT_TOKEN = environ.get(
    "BOT_TOKEN",
    "70917168:AAF8TzmnNYW721xIUUuseLU41xa5bRA"
)


# =========================================================
# 👑 ADMIN SETTINGS
# =========================================================

ADMINS = [
    int(x)
    for x in environ.get(
        "ADMINS",
        "5977931010"
    ).split()
    if x.strip()
]

OWNER_USERNAME = environ.get(
    "OWNER_USERNAME",
    "VoidXDevs"
)


# =========================================================
# 🗄️ DATABASE CONNECTION
# =========================================================

DB_URL = environ.get(
    "DATABASE_URI",
    "mongodb+srv://teshsjsg1:axxxxtz@testing.kwuyhwka.mongodb.net/?appName=testing"
)

DB_NAME = environ.get(
    "DATABASE_NAME",
    "DDL_Bot"
)


# =========================================================
# 📢 CHANNELS & LOGS
# =========================================================

BIN_CHANNEL = int(
    environ.get(
        "BIN_CHANNEL",
        "-1002686058050"
    )
)

LOG_CHANNEL = int(
    environ.get(
        "LOG_CHANNEL",
        "-1002686058050"
    )
)

PREMIUM_LOGS = int(
    environ.get(
        "PREMIUM_LOGS",
        "-1002686058050"
    )
)

VERIFIED_LOG = int(
    environ.get(
        "VERIFIED_LOG",
        "-1002686058050"
    )
)

SUPPORT_GROUP = int(
    environ.get(
        "SUPPORT_GROUP",
        "-1002686058050"
    )
)


# =========================================================
# 🔐 FORCE SUBSCRIBE / AUTH CHANNELS
# =========================================================

auth_channel_str = environ.get(
    "AUTH_CHANNEL",
    ""
).strip()

AUTH_CHANNEL = (
    [
        int(x)
        for x in auth_channel_str.split()
        if x.strip()
    ]
    if auth_channel_str
    else []
)


# =========================================================
# 🔗 LINKS & URLS
# =========================================================

CHANNEL = environ.get(
    "CHANNEL",
    "https://t.me/VoidXDevs"
)

SUPPORT = environ.get(
    "SUPPORT",
    "https://t.me/VoidXDevs"
)

TUTORIAL_LINK_1 = environ.get(
    "TUTORIAL_LINK_1",
    "https://t.me/VoidXDevs"
)

TUTORIAL_LINK_2 = environ.get(
    "TUTORIAL_LINK_2",
    "https://t.me/VoidXDevs"
)


# =========================================================
# 🔐 VERIFICATION SYSTEM
# =========================================================

# Main verification system.
#
# True:
#   Non-premium users require verification.
#
# False:
#   Verification system is disabled.
IS_VERIFY = is_enabled(
    environ.get(
        "IS_VERIFY",
        "True"
    ),
    True
)


# =========================================================
# 🔗 FIRST SHORTENER
# =========================================================

# First shortener is used for the daily verification flow.
#
# True:
#   Generate shortlink for verification.
#
# False:
#   Do not use first shortener.
IS_SHORTLINK = is_enabled(
    environ.get(
        "IS_SHORTLINK",
        "True"
    ),
    True
)

SHORTLINK_URL = environ.get(
    "SHORTLINK_URL",
    "mdiskshortner.link"
)

SHORTLINK_API = environ.get(
    "SHORTLINK_API",
    "96a3c0e8ae1b1abd429906762e38a40d3f2ec56c"
)


# =========================================================
# 🔗 SECOND VERIFICATION / SECOND SHORTENER
# =========================================================

# Disabled by default.
#
# Enable only when the second shortener is configured.
IS_SECOND_VERIFY = is_enabled(
    environ.get(
        "IS_SECOND_VERIFY",
        "False"
    ),
    False
)

SHORTLINK_WEBSITE2 = environ.get(
    "SHORTENER_WEBSITE2",
    ""
)

SHORTLINK_API2 = environ.get(
    "SHORTENER_API2",
    "")


# =========================================================
# ⏱️ VERIFICATION SETTINGS
# =========================================================

# Existing verification expiry setting.
#
# IMPORTANT:
# This value is kept for compatibility with the existing
# verification code.
VERIFY_EXPIRE = int(
    environ.get(
        "VERIFY_EXPIRE",
        "60"
    )
)


# =========================================================
# 📅 DAILY VERIFICATION SYSTEM
# =========================================================

# Number of files a normal/free user can unlock per
# calendar day after completing daily verification.
#
# Example:
#   DAILY_FREE_LIMIT = 5
#
# User verifies once for the day and can then receive
# up to 5 file links.
DAILY_FREE_LIMIT = int(
    environ.get(
        "DAILY_FREE_LIMIT",
        "5"
    )
)



SHORTLINK_MIN_WAIT = int(
    environ.get(
        "SHORTLINK_MIN_WAIT",
        "40"
    )
)


# =========================================================
# 🧹 TEMPORARY VERIFICATION DATA CLEANUP
# =========================================================

# Temporary verification/deep-link records should not
# remain in MongoDB forever.
#
# Records older than this value can be removed.
#
# Default:
#   3600 seconds = 1 hour
VERIFICATION_CLEANUP_SECONDS = int(
    environ.get(
        "VERIFICATION_CLEANUP_SECONDS",
        "3600"
    )
)


# =========================================================
# ⚙️ GENERAL SETTINGS & LIMITS
# =========================================================

FSUB = is_enabled(
    environ.get(
        "FSUB",
        "False"
    ),
    False
)

ENABLE_LIMIT = is_enabled(
    environ.get(
        "ENABLE_LIMIT",
        "True"
    ),
    True
)

MAINTENANCE_MODE = is_enabled(
    environ.get(
        "MAINTENANCE_MODE",
        "False"
    ),
    False
)


# =========================================================
# ⏰ TIME & RATE LIMIT SETTINGS
# =========================================================

TIMEZONE = environ.get(
    "TIMEZONE",
    "Asia/Kolkata"
)

PING_INTERVAL = int(
    environ.get(
        "PING_INTERVAL",
        "1200"
    )
)

SLEEP_THRESHOLD = int(
    getenv(
        "SLEEP_THRESHOLD",
        "60"
    )
)

RATE_LIMIT_TIMEOUT = int(
    environ.get(
        "RATE_LIMIT_TIMEOUT",
        "600"
    )
)


# =========================================================
# 📦 FILE LIMITS
# =========================================================

# Existing rate-limit system.
#
# DO NOT remove this.
# plugins/utils.py currently uses MAX_FILES.
MAX_FILES = int(
    environ.get(
        "MAX_FILES",
        "1"
    )
)

BATCH_LIMIT = int(
    environ.get(
        "BATCH_LIMIT",
        "60"
    )
)


# =========================================================
# 🖼️ MEDIA & IMAGES
# =========================================================

QR_CODE = environ.get(
    "QR_CODE",
    "https://graph.org/file/6afb4093d5ec5c4176979.jpg"
)

VERIFY_IMG = environ.get(
    "VERIFY_IMG",
    "https://graph.org/file/1669ab9af68eaa62c3ca4.jpg"
)

AUTH_PICS = environ.get(
    "AUTH_PICS",
    ""
)

PICS = environ.get(
    "PICS",
    "https://raw.githubusercontent.com/DevXShiva/Save-Restricted-Bot/refs/heads/main/logo.png"
)

FILE_PIC = environ.get(
    "FILE_PIC",
    "https://raw.githubusercontent.com/DevXShiva/Save-Restricted-Bot/refs/heads/main/logo.png"
)


# =========================================================
# 📝 FILE CAPTION
# =========================================================

FILE_CAPTION = environ.get(
    "FILE_CAPTION",
    script.CAPTION
)


# =========================================================
# 🌐 SERVER & APP CONFIG
# =========================================================

WORKERS = int(
    getenv(
        "WORKERS",
        "4"
    )
)

MULTI_CLIENT = False

name = str(
    environ.get(
        "name",
        "voidxdevs"
    )
)


# =========================================================
# 🚀 HEROKU / KOYEB / RAILWAY CONFIG
# =========================================================

if "DYNO" in environ:
    ON_HEROKU = True
    APP_NAME = str(
        getenv(
            "APP_NAME"
        )
    )
else:
    ON_HEROKU = False
    APP_NAME = None


# =========================================================
# 🔌 PORT CONFIG
# =========================================================

PORT = int(
    getenv(
        "PORT",
        "2626"
    )
)

NO_PORT = is_enabled(
    getenv(
        "NO_PORT",
        "False"
    ),
    False
)

HAS_SSL = is_enabled(
    getenv(
        "HAS_SSL",
        "False"
    ),
    False
)

BIND_ADDRESS = getenv(
    "WEB_SERVER_BIND_ADDRESS",
    "127.0.0.1"
)


# =========================================================
# 🌍 URL GENERATION
# =========================================================

custom_url = environ.get(
    "URL"
)

if custom_url:
    URL = custom_url

else:
    FQDN = getenv(
        "FQDN",
        BIND_ADDRESS
    )

    PROTOCOL = (
        "https"
        if HAS_SSL
        else "http"
    )

    PORT_SEGMENT = (
        ""
        if NO_PORT
        else f":{PORT}"
    )

    URL = (
        f"{PROTOCOL}://"
        f"{FQDN}"
        f"{PORT_SEGMENT}/"
    )


# =========================================================
# 🛟 DEFAULT URL FALLBACK
# =========================================================

if not URL or URL == "/":
    URL = (
        "https://"
        "forward-jolyn-vnnmbs-62200c9.koyeb.app/"
    )
