# Bliss Baby Price & Offer Tracker: one-page guide

**What it does.** Every Monday it checks Bliss Baby's prices on its own site automatically, compares them with prices collected by hand from Amazon, Walmart, Sam's Club, TikTok Shop, Babylist, Kohl's and Delta Children, and lists what needs attention: where the site is overpriced, where Bliss's own Amazon price undercuts its partners, where the Amazon Buy Box is at risk, and what each site order earns.

**Open it.** Use the dashboard link (bookmark it). Nothing to install. If it says the app is asleep, click the button to wake it (about 30 seconds).

## Your weekly routine (about 10 minutes; a little longer once a month)
1. **Monday morning:** the automatic check runs by itself at about 8:15 a.m. New York time. Nothing to do.
2. **Collect the hand-checked stores.** Every store except the Bliss site forbids automated collection in its terms (Kohl's blocks it instead), so a person checks them. Open each store in a **private window, without logging in**. How often: **Amazon and Walmart weekly** (they move most and matter most), **Sam's Club and TikTok every 2 weeks**, **Babylist, Kohl's and Delta Children monthly**. The dashboard reminds you when one is due.
3. Go to **Enter prices**, pick the store, change the prices that moved (add rows for new items), set the date, press **Save**.
4. Read **This week**. Deal with the red "Act now" items first.

## The tabs
- **This week:** headline numbers and alerts. 🔴 Act now, 🟠 Watch, 🔵 Info.
- **Price table:** latest price of every product in every channel. The cheapest is highlighted green; "Site vs cheapest" shows how far above it the Bliss site is. Below that: price per ounce against competitors, and each store's free-shipping line.
- **History:** how one product's price moved in each channel. Hover for details; "Show as a table" lists the numbers.
- **Profit per order:** pick a product or set, a price, a discount, free shipping or not, a gift. It shows, step by step, what Bliss keeps.
- **Enter prices:** where the hand-collected prices go.

## What the alerts mean
- **Site is X% above another channel:** shoppers who check one other tab will buy there.
- **Bliss's own Amazon price is below partners:** Bliss sets this price itself; it undercuts the site and retail partners.
- **Cheaper elsewhere than on Amazon:** Amazon can remove Bliss's Buy Box, which forces the Amazon price down.
- **Price moved:** a rollback or coupon that may spread to other stores.
- **Prices are X days old:** that store is due for a hand check.
- **Unrecognised item / check failed:** a new product, something that shouldn't be live, or a store that couldn't be read.

## Settings
- **Cost assumptions and alert sensitivity:** in the left sidebar (product cost 25%, $4.50 pick/pack/ship, 3% payment fee are placeholders from the brief).
- **Channels, products and alert thresholds:** in `config.py` (plain English comments).

## If something goes wrong
- **Email from GitHub saying the weekly run failed:** open the repository, then **Actions**, then **Weekly price check**, then **Run workflow** to try again. If a store changed its website, the alert says which one.
- **"Could not save" on Enter prices:** the GitHub access key has expired. Create a new one (GitHub, then Settings, Developer settings, Fine-grained tokens; access to this repository only; "Contents: Read and write") and paste it into the app's **Settings, then Secrets** as `GITHUB_TOKEN`.
- **Run a check right now:** Actions, then Weekly price check, then **Run workflow**.

## Limits (by design)
Hand-collected stores are only as fresh as the last entry. Prices are the shelf price shown without logging in; coupons and member prices go in the note. Profit figures use placeholder costs, not Bliss's real numbers.

*Files:* `app.py` (dashboard), `collect.py` (weekly check), `analysis.py` (alerts and math), `config.py` (settings), `data/price_history.csv` (every price ever collected), `.github/workflows/weekly.yml` (the Monday schedule).
