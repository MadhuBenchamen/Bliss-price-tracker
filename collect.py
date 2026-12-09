"""Weekly collector: reads public product data from the Shopify stores that allow it
and adds today's prices to data/price_history.csv.

Run:  python collect.py
Test without internet:  python collect.py --offline tests/sample_products.json --channel helloblissbaby.com
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys

import config

USER_AGENT = "BlissBabyPriceTracker/1.0 (weekly price check; contact: site owner)"


def classify(title):
    """Map a store's product title to one of our product keys (or None if not a Bliss skincare item)."""
    t = title.lower().replace("-", " ")
    for words, key in config.TITLE_RULES:
        if words in t:
            return key
    return None


def fetch(url):
    import requests  # imported here so offline tests don't need it
    r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
    r.raise_for_status()
    return r.json()


def rows_from_shopify(data, channel, today):
    rows, unmapped = [], []
    for p in data.get("products", []):
        key = classify(p.get("title", ""))
        if key is None:
            unmapped.append(p.get("title", ""))
            continue
        v = (p.get("variants") or [{}])[0]
        price = float(v.get("price") or 0)
        was = v.get("compare_at_price")
        was = float(was) if was and float(was) > price else ""
        rows.append({
            "date": today, "channel": channel, "brand": "Bliss Baby", "product_key": key,
            "product_name": p.get("title", ""),
            "size_oz": config.PRODUCTS.get(key, {}).get("size_oz") or "",
            "price": f"{price:.2f}", "was_price": was,
            "in_stock": "yes" if v.get("available", True) else "no",
            "source": "automatic", "note": "",
        })
    return rows, unmapped


def load_history(path):
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save_history(path, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=config.COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in config.COLUMNS})


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", help="read products JSON from this file instead of the internet")
    ap.add_argument("--channel", default=config.SITE, help="channel name for --offline")
    ap.add_argument("--date", help="override today's date (YYYY-MM-DD), for testing")
    args = ap.parse_args()

    today = args.date or dt.date.today().isoformat()
    history = load_history(config.HISTORY_FILE)
    report = {"run_at_utc": dt.datetime.utcnow().strftime("%Y-%m-%d %H:%M"), "date": today,
              "channels": {}, "errors": {}, "unmapped": {}}

    sources = {args.channel: args.offline} if args.offline else config.AUTO_SOURCES
    new_rows = []
    for channel, src in sources.items():
        try:
            data = json.load(open(src, encoding="utf-8")) if args.offline else fetch(src)
            rows, unmapped = rows_from_shopify(data, channel, today)
            new_rows += rows
            report["channels"][channel] = len(rows)
            if unmapped:
                report["unmapped"][channel] = unmapped
        except Exception as e:  # keep going: one failing store shouldn't stop the others
            report["errors"][channel] = str(e)[:300]

    # Re-running on the same day replaces that day's automatic rows for those channels.
    done = {(r["channel"]) for r in new_rows}
    history = [r for r in history
               if not (r.get("date") == today and r.get("source") == "automatic" and r.get("channel") in done)]
    history += new_rows
    history.sort(key=lambda r: (r.get("date", ""), r.get("channel", ""), r.get("brand", ""), r.get("product_key", "")))
    save_history(config.HISTORY_FILE, history)
    with open(config.LAST_RUN_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))
    # Fail the run (so GitHub emails the owner) only if every source failed.
    if report["errors"] and not report["channels"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
