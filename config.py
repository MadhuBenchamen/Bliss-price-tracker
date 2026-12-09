"""Settings for the Bliss Baby price & offer tracker.

Everything a non-developer might want to change lives here:
channels, products, and the placeholder cost assumptions.
"""

# --- Cost assumptions (placeholders from the brief; change in the app sidebar too) ---
PRODUCT_COST_SHARE = 0.25      # product cost = 25% of the shelf price of the bottles inside
PICK_PACK_SHIP = 4.50          # cost per order to pick, pack and ship
PAYMENT_FEE = 0.03             # payment fee as a share of what the shopper pays

# --- Alert settings ---
SITE_PREMIUM_ALERT = 0.15      # alert when the Bliss site is more than 15% above the cheapest channel
UNDERCUT_ALERT = 0.10          # alert when Bliss's own Amazon price is >10% below a partner channel
PRICE_MOVE_ALERT = 0.05        # alert when a price moves 5% or more since the last check

SITE = "helloblissbaby.com"

# Channels: free-shipping threshold, whether prices may be collected automatically,
# whether Bliss itself sets the price there, and how often a person should re-check it.
# Only the Bliss site is automatic. Every other store's terms forbid automated collection
# (Amazon, Walmart, Sam's Club, TikTok, Babylist, Delta Children) or the store blocks it (Kohl's),
# so a person checks those by hand.
CHANNELS = {
    "helloblissbaby.com": {"free_ship": 49,   "auto": True,  "bliss_sets_price": True,  "check_every_days": 7},
    "Amazon":             {"free_ship": 25,   "auto": False, "bliss_sets_price": True,  "check_every_days": 7},   # Bliss sells on Amazon itself
    "Walmart.com":        {"free_ship": 35,   "auto": False, "bliss_sets_price": False, "check_every_days": 7},   # sold and shipped by Walmart
    "SamsClub.com":       {"free_ship": 50,   "auto": False, "bliss_sets_price": False, "check_every_days": 14},  # Plus members
    "TikTok Shop":        {"free_ship": None, "auto": False, "bliss_sets_price": True,  "check_every_days": 14},
    "Babylist":           {"free_ship": 45,   "auto": False, "bliss_sets_price": False, "check_every_days": 30},
    "Kohl's":             {"free_ship": 49,   "auto": False, "bliss_sets_price": False, "check_every_days": 30},
    "deltachildren.com":  {"free_ship": None, "auto": False, "bliss_sets_price": False, "check_every_days": 30},
}

# Automatic source: the Bliss site's own public product data (no login, allowed by its terms)
AUTO_SOURCES = {
    "helloblissbaby.com": "https://www.helloblissbaby.com/products.json?limit=250",
}

SITE_SHIPPING_FEE = 4.99  # what the Bliss site charges under its free-shipping threshold

# Bliss products. "contents" lists the single items inside a set, so the tool can
# compare a set with buying the same items one by one.
PRODUCTS = {
    "lotion":           {"name": "Cuddly Cloud Baby Lotion", "size_oz": 8,   "contents": ["lotion"]},
    "wash":             {"name": "Head to Toe Shampoo + Body Wash", "size_oz": 8, "contents": ["wash"]},
    "oil":              {"name": "Glow Up Soothing Baby Oil", "size_oz": 4,  "contents": ["oil"]},
    "rash":             {"name": "Happy Cheeks Diaper Rash Spray", "size_oz": 3, "contents": ["rash"]},
    "spf50_lotion":     {"name": "Mineral Sunscreen SPF 50 Lotion", "size_oz": 3, "contents": ["spf50_lotion"]},
    "spf50_stick":      {"name": "Mineral Sunstick SPF 50", "size_oz": 0.6, "contents": ["spf50_stick"]},
    "spf30_lotion":     {"name": "Mineral Sunscreen SPF 30 Lotion", "size_oz": 3, "contents": ["spf30_lotion"]},
    "gift_set":         {"name": "Baby Care Essentials Gift Set", "size_oz": None, "contents": ["lotion", "rash", "wash"]},
    "welcome_home":     {"name": "Welcome Home Bundle", "size_oz": None, "contents": ["rash", "lotion", "wash", "oil"]},
    "wash_lotion_set":  {"name": "Wash + Lotion set (Bath Time / Bath Bundle)", "size_oz": 16, "contents": ["wash", "lotion"]},
    "sun_set":          {"name": "Sun Set (SPF 50 lotion + stick)", "size_oz": None, "contents": ["spf50_lotion", "spf50_stick"]},
    "sun_care_bundle":  {"name": "Sun Care Bundle (SPF 50 lotion + 2 sticks)", "size_oz": None, "contents": ["spf50_lotion", "spf50_stick", "spf50_stick"]},
    "sun_kit":          {"name": "Sun Kit (SPF 50 + SPF 30 + stick)", "size_oz": None, "contents": ["spf50_lotion", "spf30_lotion", "spf50_stick"]},
    "wash_duo":         {"name": "Wash Duo (2 x wash)", "size_oz": 16, "contents": ["wash", "wash"]},
    "oil_duo":          {"name": "Glow Up Duo (2 x oil)", "size_oz": 8, "contents": ["oil", "oil"]},
    "rash_duo":         {"name": "Diaper Duo (2 x rash spray)", "size_oz": 6, "contents": ["rash", "rash"]},
    "rash_trio":        {"name": "Rash spray 3-pack", "size_oz": 9, "contents": ["rash", "rash", "rash"]},
    "spf50_lotion_duo": {"name": "SPF 50 Lotion Duo", "size_oz": 6, "contents": ["spf50_lotion", "spf50_lotion"]},
    "sunstick_duo":     {"name": "Sunstick Duo", "size_oz": 1.2, "contents": ["spf50_stick", "spf50_stick"]},
}

# Words in a product title -> product key. Checked in order; first match wins.
TITLE_RULES = [
    ("gift set", "gift_set"), ("welcome home", "welcome_home"), ("sun care", "sun_care_bundle"),
    ("sun kit", "sun_kit"), ("sun set", "sun_set"), ("bath time", "wash_lotion_set"),
    ("wash duo", "wash_duo"), ("glow up duo", "oil_duo"), ("diaper duo", "rash_duo"),
    ("spf 50 lotion duo", "spf50_lotion_duo"), ("sunstick duo", "sunstick_duo"),
    ("stick", "spf50_stick"), ("spf 30", "spf30_lotion"), ("sunscreen", "spf50_lotion"),
    ("towel", None), ("lotion", "lotion"), ("shampoo", "wash"), ("wash", "wash"),
    ("oil", "oil"), ("rash", "rash"),
]

# Plain product types, used to compare Bliss with competitors' differently named products
CATEGORY = {
    "lotion": "Baby lotion", "wash": "Shampoo + body wash", "oil": "Baby oil", "rash": "Diaper rash cream / spray",
    "spf50_lotion": "SPF 50 mineral lotion", "spf50_stick": "SPF 50 mineral stick", "spf30_lotion": "SPF 30 mineral lotion",
    "spf30_spray": "SPF 30 mineral spray", "wash_lotion_set": "Wash + lotion set", "lotion_duo": "Lotion duo",
    "lotion_rash_set": "Lotion + rash cream set", "sunstick_duo": "SPF 50 stick duo", "gift_set": "3-piece gift set",
    "oil_duo": "Baby oil duo", "wash_duo": "Wash duo", "rash_duo": "Rash cream duo", "rash_trio": "Rash cream 3-pack",
    "sun_set": "SPF 50 lotion + stick set", "sun_care_bundle": "SPF 50 lotion + 2 sticks", "sun_kit": "3-piece sun kit",
    "welcome_home": "4-piece set", "spf50_lotion_duo": "SPF 50 lotion duo",
}

HISTORY_FILE = "data/price_history.csv"
LAST_RUN_FILE = "data/last_run.json"
COLUMNS = ["date", "channel", "brand", "product_key", "product_name", "size_oz",
           "price", "was_price", "in_stock", "source", "note"]
