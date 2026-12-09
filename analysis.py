"""The tracker's logic: latest prices, comparisons, alerts and per-order profit.
Kept separate from the dashboard so it can be tested on its own."""
import datetime as dt

import pandas as pd

import config


def load(df):
    df = df.copy()
    df["date"] = pd.to_datetime(df["date"])
    for c in ["price", "was_price", "size_oz"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["brand"] = df["brand"].fillna("Bliss Baby")
    return df


def latest(df):
    """Most recent price for each channel + brand + product."""
    df = df.sort_values("date")
    return df.groupby(["channel", "brand", "product_key"], as_index=False).last()


def singles_value(key, site_prices):
    """Shelf value of a set's contents at the Bliss site's single prices."""
    items = config.PRODUCTS.get(key, {}).get("contents", [key])
    vals = [site_prices.get(i) for i in items]
    return None if any(v is None or pd.isna(v) for v in vals) else round(sum(vals), 2)


def price_table(lat):
    """Products x channels, Bliss Baby only, with the site's premium over the cheapest channel."""
    b = lat[lat["brand"] == "Bliss Baby"]
    t = b.pivot_table(index="product_key", columns="channel", values="price", aggfunc="first")
    order = [c for c in config.CHANNELS if c in t.columns]
    t = t[order]
    others = t.drop(columns=[config.SITE], errors="ignore")
    t["Cheapest"] = others.min(axis=1)
    t["Cheapest at"] = others.apply(lambda r: r.idxmin() if r.notna().any() else None, axis=1)
    if config.SITE in t.columns:
        t["Site vs cheapest"] = t[config.SITE] / t["Cheapest"] - 1
    t.index = [config.PRODUCTS.get(k, {}).get("name", k) for k in t.index]
    return t


def alerts(df, today=None, site_premium=config.SITE_PREMIUM_ALERT, undercut=config.UNDERCUT_ALERT,
           move=config.PRICE_MOVE_ALERT, last_run=None):
    """Return a list of dicts: level ('Act now' / 'Watch' / 'Info'), what, why."""
    today = pd.Timestamp(today or dt.date.today())
    out = []
    lat = latest(df)
    b = lat[lat["brand"] == "Bliss Baby"]
    by_key = {k: g.set_index("channel")["price"].to_dict() for k, g in b.groupby("product_key")}
    name = lambda k: config.PRODUCTS.get(k, {}).get("name", k)

    for k, prices in by_key.items():
        site = prices.get(config.SITE)
        others = {c: p for c, p in prices.items() if c != config.SITE and pd.notna(p)}
        # 1. Site priced well above the cheapest place to buy
        if site and others:
            c_min = min(others, key=others.get)
            gap = site / others[c_min] - 1
            if gap > site_premium:
                out.append({"level": "Act now" if gap > 0.30 else "Watch",
                            "what": f"{name(k)}: the Bliss site (${site:.2f}) is {gap:.0%} above {c_min} (${others[c_min]:.2f})",
                            "why": "Shoppers who check one other tab will buy there instead."})
        # 2. Bliss's own Amazon price undercuts partners and the site (one alert per product)
        amz = prices.get("Amazon")
        if amz:
            under = {c: p for c, p in prices.items()
                     if c in ("Babylist", "deltachildren.com", "Kohl's", "TikTok Shop", config.SITE)
                     and pd.notna(p) and (p - amz) / p > undercut}
            if under:
                lo, hi = min((p - amz) / p for p in under.values()), max((p - amz) / p for p in under.values())
                span = f"{lo:.0%}" if round(lo, 2) == round(hi, 2) else f"{lo:.0%}-{hi:.0%}"
                out.append({"level": "Act now",
                            "what": f"{name(k)}: Bliss's own Amazon price (${amz:.2f}) is {span} below {', '.join(sorted(under))}",
                            "why": "Bliss sets this price itself. It undercuts its own site and its retail partners."})
            # 3. Buy Box risk: cheaper somewhere else than on Amazon
            cheaper = {c: p for c, p in prices.items() if c != "Amazon" and pd.notna(p) and p < amz - 0.005}
            if cheaper:
                c_min = min(cheaper, key=cheaper.get)
                out.append({"level": "Act now",
                            "what": f"{name(k)}: cheaper at {c_min} (${cheaper[c_min]:.2f}) than on Amazon (${amz:.2f})",
                            "why": "Amazon can remove Bliss's Buy Box when the same item is cheaper elsewhere, so Bliss's Amazon price gets pulled down."})

    # 4. Price moves since the previous check
    d = df.sort_values("date")
    for (c, br, k), g in d.groupby(["channel", "brand", "product_key"]):
        g = g.dropna(subset=["price"])
        if len(g) >= 2:
            prev, cur = g.iloc[-2]["price"], g.iloc[-1]["price"]
            if prev and abs(cur / prev - 1) >= move:
                out.append({"level": "Watch",
                            "what": f"{br} {name(k)} at {c}: ${prev:.2f} -> ${cur:.2f} ({cur / prev - 1:+.0%})",
                            "why": "Price moved since the last check. Rollbacks and coupons spread to other stores."})

    # 5. Hand-collected channels that need updating
    for c, info in config.CHANNELS.items():
        if info["auto"]:
            continue
        cd = df[df["channel"] == c]
        if len(cd):
            age = (today - cd["date"].max()).days
            if age > info["check_every_days"]:
                out.append({"level": "Watch", "what": f"{c} prices are {age} days old (re-check every {info['check_every_days']} days)",
                            "why": "Collect them by hand on the 'Enter prices' tab. This store can't be checked automatically."})

    # 6. Out of stock on the Bliss site, new or unrecognised products, failed sources
    s = b[(b["channel"] == config.SITE) & (b.get("in_stock", "yes") == "no")]
    for k in s["product_key"]:
        out.append({"level": "Act now", "what": f"{name(k)} is out of stock on the Bliss site", "why": "Lost sales on the site."})
    if last_run:
        for c, titles in last_run.get("unmapped", {}).items():
            for t in titles:
                out.append({"level": "Info", "what": f"{c} lists an item the tracker doesn't recognise: '{t}'",
                            "why": "New product, or something that shouldn't be live. Add it to config.py if it should be tracked."})
        for c, e in last_run.get("errors", {}).items():
            out.append({"level": "Act now", "what": f"Automatic check of {c} failed", "why": e})

    rank = {"Act now": 0, "Watch": 1, "Info": 2}
    return sorted(out, key=lambda a: rank[a["level"]])


def order_profit(price, shelf_value, shipping_charged=0.0, cost_share=config.PRODUCT_COST_SHARE,
                 pick_pack_ship=config.PICK_PACK_SHIP, payment_fee=config.PAYMENT_FEE, extra_cost=0.0):
    """Step-by-step profit on one site order, using the brief's placeholder costs."""
    paid = price + shipping_charged
    steps = [
        ("Shopper pays (price + shipping charged)", paid),
        (f"Product cost ({cost_share:.0%} of ${shelf_value:.2f} shelf value of the bottles inside)", -cost_share * shelf_value),
        ("Pick, pack & ship", -pick_pack_ship),
        (f"Payment fee ({payment_fee:.0%} of what the shopper pays)", -payment_fee * paid),
    ]
    if extra_cost:
        steps.append(("Extra cost (e.g., free gift)", -extra_cost))
    profit = sum(v for _, v in steps)
    return steps, profit
