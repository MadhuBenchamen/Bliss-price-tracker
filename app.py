"""Bliss Baby price & offer tracker - the dashboard.
Open it in a browser; nothing to install for the person using it."""
import base64
import datetime as dt
import io
import json
import os

import altair as alt
import pandas as pd
import requests
import streamlit as st

import analysis
import config

st.set_page_config(page_title="Bliss Baby price tracker", page_icon="🧴", layout="wide")

# Fixed colour per channel (never reassigned when filters change).
CHANNEL_COLORS = {"helloblissbaby.com": "#257de0", "Amazon": "#f47230", "Walmart.com": "#00b894",
                  "SamsClub.com": "#f2a600", "Babylist": "#ee7fac", "Kohl's": "#008a17",
                  "deltachildren.com": "#6a4ce2", "TikTok Shop": "#ec4647"}


# ---------- Data: read from GitHub if connected (always fresh), otherwise the local copy ----------
def secret(name):
    try:
        return st.secrets[name]
    except Exception:
        return os.environ.get(name)


REPO, TOKEN, BRANCH = secret("GITHUB_REPO"), secret("GITHUB_TOKEN"), secret("GITHUB_BRANCH") or "main"
API = f"https://api.github.com/repos/{REPO}/contents/" if REPO else None
HDRS = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/vnd.github+json"} if TOKEN else {}


def gh_get(path):
    r = requests.get(API + path, headers=HDRS, params={"ref": BRANCH}, timeout=20)
    r.raise_for_status()
    j = r.json()
    return base64.b64decode(j["content"]).decode("utf-8"), j["sha"]


@st.cache_data(ttl=600)
def read_text(path):
    if REPO and TOKEN:
        try:
            return gh_get(path)[0]
        except Exception:
            pass
    with open(path, encoding="utf-8") as f:
        return f.read()


def load_data():
    df = pd.read_csv(io.StringIO(read_text(config.HISTORY_FILE)))
    try:
        last_run = json.loads(read_text(config.LAST_RUN_FILE))
    except Exception:
        last_run = None
    return analysis.load(df), last_run


df, last_run = load_data()
lat = analysis.latest(df)
name = lambda k: config.PRODUCTS.get(k, {}).get("name", k)

# ---------- Sidebar: the assumptions anyone can change ----------
with st.sidebar:
    st.header("Assumptions")
    st.caption("Placeholders from the brief. Change them and every number updates.")
    cost_share = st.slider("Product cost, % of shelf price", 10, 50, int(config.PRODUCT_COST_SHARE * 100)) / 100
    pps = st.number_input("Pick, pack & ship per order ($)", 0.0, 20.0, config.PICK_PACK_SHIP, 0.25)
    fee = st.slider("Payment fee, %", 0.0, 6.0, config.PAYMENT_FEE * 100, 0.1) / 100
    st.header("Alert sensitivity")
    prem = st.slider("Flag site prices above the cheapest by more than", 0, 50, int(config.SITE_PREMIUM_ALERT * 100), format="%d%%") / 100
    st.divider()
    auto_dates = df[df["source"] == "automatic"]["date"]
    st.caption(f"Last automatic update: **{auto_dates.max():%b %d, %Y}**" if len(auto_dates) else "No automatic update yet")
    st.caption("Saving hand-entered prices: " + ("**connected to GitHub**" if REPO and TOKEN else "**download mode** (see How it works)"))

st.title("Bliss Baby: price & offer tracker")
st.caption("Where Bliss Baby is cheapest, where prices clash, and what each site order earns. "
           "The Bliss site is checked automatically every week. Every other store is checked by hand, "
           "because their terms forbid automated collection (or, for Kohl's, the site blocks it).")

tab_week, tab_table, tab_hist, tab_profit, tab_enter, tab_help = st.tabs(
    ["This week", "Price table", "History", "Profit per order", "Enter prices", "How it works"])

# ---------- This week ----------
with tab_week:
    al = analysis.alerts(df, site_premium=prem, last_run=last_run)
    pt = analysis.price_table(lat)
    gaps = pt["Site vs cheapest"].dropna() if "Site vs cheapest" in pt else pd.Series(dtype=float)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Act now", sum(a["level"] == "Act now" for a in al))
    c2.metric("Watch", sum(a["level"] == "Watch" for a in al))
    c3.metric("Site vs cheapest, typical gap", f"{gaps.median():+.0%}" if len(gaps) else "n/a")
    manual = df[df["source"] != "automatic"]
    age = (pd.Timestamp.today().normalize() - manual["date"].max()).days if len(manual) else None
    c4.metric("Hand-collected prices last updated", "n/a" if age is None else ("today" if age == 0 else f"{age} day{'s' if age != 1 else ''} ago"))
    st.subheader("Alerts")
    if not al:
        st.success("Nothing needs attention this week.")
    for level, icon in [("Act now", "🔴"), ("Watch", "🟠"), ("Info", "🔵")]:
        items = [a for a in al if a["level"] == level]
        if items:
            st.markdown(f"**{icon} {level}** ({len(items)})")
            for a in items:
                st.markdown(f"- {a['what']}  \n  <span style='color:gray'>{a['why']}</span>", unsafe_allow_html=True)

# ---------- Price table ----------
with tab_table:
    st.subheader("Latest price of each Bliss Baby product, by channel")
    st.caption("Blank = not sold there or not collected. The cheapest price in each row is highlighted green. 'Site vs cheapest' compares the Bliss site with the cheapest other channel.")
    money = {c: "${:.2f}" for c in pt.columns if c not in ("Cheapest at", "Site vs cheapest")}
    st.dataframe(pt.style.format(money, na_rep="").format({"Site vs cheapest": "{:+.0%}"}, na_rep="")
                 .highlight_min(axis=1, subset=[c for c in pt.columns if c in config.CHANNELS], props="background-color: #c9f2df; color: #0b3d2c; font-weight: 600;"),
                 width="stretch")
    st.subheader("Price per ounce vs competitors")
    comp = lat[lat["size_oz"].notna() & lat["price"].notna()].copy()
    comp["Price per oz"] = comp["price"] / comp["size_oz"]
    cat = lambda k: config.CATEGORY.get(k, name(k))
    keys = st.multiselect("Product types", sorted(comp["product_key"].unique(), key=cat), default=[k for k in ["lotion", "wash", "oil", "rash"] if k in set(comp["product_key"])], format_func=cat)
    show = comp[comp["product_key"].isin(keys)].copy()
    show["Type"] = show["product_key"].map(cat)
    show["Product"] = show.apply(lambda r: r["product_name"] if isinstance(r["product_name"], str) and r["product_name"] else name(r["product_key"]), axis=1)
    show = show[["Type", "brand", "Product", "channel", "size_oz", "price", "Price per oz", "date"]]
    st.dataframe(show.sort_values(["Type", "Price per oz"]).rename(columns={"brand": "Brand", "channel": "Channel", "size_oz": "Size (oz)", "price": "Price", "date": "Collected"}),
                 width="stretch", hide_index=True,
                 column_config={"Price": st.column_config.NumberColumn(format="$%.2f"), "Price per oz": st.column_config.NumberColumn(format="$%.2f"), "Collected": st.column_config.DateColumn()})
    st.subheader("Free shipping starts at")
    st.dataframe(pd.DataFrame([{"Channel": c, "Free shipping from": f"${i['free_ship']}" if i["free_ship"] else "not known"} for c, i in config.CHANNELS.items()]), hide_index=True)

# ---------- History ----------
with tab_hist:
    keys = sorted(df[df["brand"] == "Bliss Baby"]["product_key"].unique())
    k = st.selectbox("Product", keys, index=keys.index("lotion") if "lotion" in keys else 0, format_func=name)
    h = df[(df["product_key"] == k) & (df["brand"] == "Bliss Baby")].dropna(subset=["price"])
    chans = [c for c in CHANNEL_COLORS if c in set(h["channel"])]
    chart = alt.Chart(h).mark_line(point=alt.OverlayMarkDef(size=64), strokeWidth=2).encode(
        x=alt.X("date:T", title=None),
        y=alt.Y("price:Q", title="Price ($)", scale=alt.Scale(zero=False)),
        color=alt.Color("channel:N", scale=alt.Scale(domain=chans, range=[CHANNEL_COLORS[c] for c in chans]), legend=alt.Legend(title=None, orient="top")),
        tooltip=[alt.Tooltip("channel:N", title="Channel"), alt.Tooltip("date:T", title="Date"), alt.Tooltip("price:Q", title="Price", format="$.2f"), alt.Tooltip("source:N", title="Collected")],
    ).properties(height=320, title=f"Price of {name(k)} by channel")
    st.altair_chart(chart, width="stretch")
    with st.expander("Show as a table"):
        st.dataframe(h[["date", "channel", "price", "was_price", "source", "note"]].sort_values(["date", "channel"]), hide_index=True, width="stretch")

# ---------- Profit per order ----------
with tab_profit:
    st.subheader("What one order on the Bliss site earns")
    st.caption("Uses the assumptions in the sidebar. Product cost is based on the shelf price of the bottles inside, so a discount does not make the bottles cheaper.")
    site_prices = lat[(lat["channel"] == config.SITE) & (lat["brand"] == "Bliss Baby")].set_index("product_key")["price"].to_dict()
    sellable = [k for k in config.PRODUCTS if analysis.singles_value(k, site_prices)]
    a, b = st.columns(2)
    with a:
        k = st.selectbox("Product or set", sellable, index=sellable.index("wash_lotion_set") if "wash_lotion_set" in sellable else 0, format_func=name, key="pk")
        shelf = analysis.singles_value(k, site_prices)
        base = site_prices.get(k, shelf)
        price = st.number_input("Price the shopper pays for it ($)", 0.0, 500.0, float(base), 0.5)
        disc = st.slider("Extra discount (e.g., subscription), %", 0, 40, 0) / 100
        free = st.checkbox(f"Ships free (site threshold ${config.CHANNELS[config.SITE]['free_ship']})", value=price * (1 - disc) >= config.CHANNELS[config.SITE]["free_ship"])
        gift = st.number_input("Cost of a free gift, if any ($)", 0.0, 20.0, 0.0, 0.25)
    with b:
        paid_price = round(price * (1 - disc), 2)
        steps, profit = analysis.order_profit(paid_price, shelf, 0.0 if free else config.SITE_SHIPPING_FEE, cost_share, pps, fee, gift)
        st.table(pd.DataFrame([{"Step": s, "Amount": f"{'-' if v < 0 else ''}${abs(v):.2f}"} for s, v in steps]))
        st.metric("Bliss makes on this order", f"${profit:,.2f}", f"{profit / steps[0][1]:.0%} of what the shopper pays" if steps[0][1] else None)

# ---------- Enter prices ----------
with tab_enter:
    st.subheader("Enter prices collected by hand")
    st.caption("Open the store in a private window (no login), check the prices, update them here and save. Amazon and Walmart weekly, Sam's Club and TikTok every 2 weeks, Babylist, Kohl's and Delta Children monthly.")
    hand = [c for c, i in config.CHANNELS.items() if not i["auto"]] + ["Competitor (Amazon)", "Competitor (Walmart.com)"]
    ch = st.selectbox("Store", hand)
    real_ch = ch.replace("Competitor (", "").rstrip(")")
    is_comp = ch.startswith("Competitor")
    cur = lat[(lat["channel"] == real_ch) & ((lat["brand"] != "Bliss Baby") if is_comp else (lat["brand"] == "Bliss Baby"))]
    edit = cur[["brand", "product_key", "product_name", "size_oz", "price", "was_price", "note"]].reset_index(drop=True)
    when = st.date_input("Date checked", dt.date.today())
    st.caption("Change the prices that moved, add rows for new items, then press Save. Leave a price blank if the item wasn't found.")
    new = st.data_editor(edit, num_rows="dynamic", width="stretch", hide_index=True, key=f"ed_{ch}",
                         column_config={"brand": "Brand", "product_key": st.column_config.SelectboxColumn("Product", options=sorted(set(config.PRODUCTS) | set(config.CATEGORY)) + ["other"]),
                                        "product_name": "Name as listed", "size_oz": st.column_config.NumberColumn("Size (oz)"),
                                        "price": st.column_config.NumberColumn("Price ($)", format="$%.2f"),
                                        "was_price": st.column_config.NumberColumn("Crossed-out price ($)", format="$%.2f"), "note": "Note"})
    if st.button("Save these prices", type="primary"):
        add = new.dropna(subset=["price"]).copy()
        add["brand"] = add["brand"].fillna("Bliss Baby")
        add["date"], add["channel"], add["in_stock"], add["source"] = when.isoformat(), real_ch, "yes", "by hand"
        add = add[config.COLUMNS]
        if REPO and TOKEN:
            text, sha = gh_get(config.HISTORY_FILE)
            text = text.rstrip("\n") + "\n" + add.to_csv(index=False, header=False)
            body = {"message": f"Hand-collected prices: {real_ch} {when}", "content": base64.b64encode(text.encode()).decode(), "sha": sha, "branch": BRANCH}
            r = requests.put(API + config.HISTORY_FILE, headers=HDRS, json=body, timeout=20)
            if r.ok:
                st.cache_data.clear()
                st.success(f"Saved {len(add)} prices for {real_ch}. The dashboard now uses them.")
            else:
                st.error(f"Could not save to GitHub ({r.status_code}). Check the token in the app's settings.")
        else:
            st.warning("This copy isn't connected to GitHub, so it can't save by itself. Download the rows below and add them to data/price_history.csv on GitHub (see How it works).")
            st.download_button("Download the new rows (CSV)", add.to_csv(index=False), f"prices_{real_ch}_{when}.csv")

# ---------- How it works ----------
with tab_help:
    st.markdown(open("GUIDE.md", encoding="utf-8").read() if os.path.exists("GUIDE.md") else "See GUIDE.md")
