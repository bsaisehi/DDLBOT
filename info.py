# =========================================================
# 🔐 VERIFICATION & SHORTENER
# =========================================================

IS_VERIFY = is_enabled(
    environ.get("IS_VERIFY", "True"),
    True
)

# First shortener
IS_SHORTLINK = is_enabled(
    environ.get("IS_SHORTLINK", "True"),
    True
)

# Second verification / second shortener
IS_SECOND_VERIFY = is_enabled(
    environ.get("IS_SECOND_VERIFY", "False"),
    False
)

# Verification validity
# User ek baar verify karega aur current calendar day ke liye verified rahega.
VERIFY_EXPIRE = int(
    environ.get("VERIFY_EXPIRE", "60")
)

# =========================================================
# 🔗 FIRST SHORTENER
# =========================================================

SHORTLINK_URL = environ.get(
    "SHORTLINK_URL",
    "mdiskshortner.link"
)

SHORTLINK_API = environ.get(
    "SHORTLINK_API",
    "96a3c0e8ae1b1abd429906762e38a40d3f2ec56c"
)

# =========================================================
# 🔗 SECOND SHORTENER
# =========================================================

SHORTLINK_WEBSITE2 = environ.get(
    "SHORTENER_WEBSITE2",
    ""
)

SHORTLINK_API2 = environ.get(
    "SHORTENER_API2",
    ""
)

# =========================================================
# 📅 DAILY VERIFICATION / FILE LIMIT
# =========================================================

# Ek calendar day mein free user maximum 5 files unlock kar sakta hai.
DAILY_FREE_LIMIT = int(
    environ.get("DAILY_FREE_LIMIT", "5")
)

# Shortlink generate hone ke baad minimum 40 sec
# ke andar deep-link open hua to bypass attempt maana jayega.
SHORTLINK_MIN_WAIT = int(
    environ.get("SHORTLINK_MIN_WAIT", "40")
)

# Temporary verification/deep-link records ko cleanup
# karne ke liye retention time.
VERIFICATION_CLEANUP_SECONDS = int(
    environ.get("VERIFICATION_CLEANUP_SECONDS", "3600")
)
