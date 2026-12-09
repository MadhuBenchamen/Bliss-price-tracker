# Bliss Baby price & offer tracker

A weekly price and offer tracker for Bliss Baby, with a dashboard a non-technical person can open.

- **How to use it:** see [GUIDE.md](GUIDE.md) (one page).
- **Dashboard:** `app.py` (Streamlit).
- **Weekly check:** `collect.py`, run every Monday by `.github/workflows/weekly.yml`.
- **Data:** `data/price_history.csv`. Bliss site and Delta Children are collected automatically from their public product data; Amazon, Walmart, Sam's Club, Babylist, Kohl's and TikTok Shop are collected by hand, because those stores forbid automated collection.
- **Settings:** `config.py`.

Run locally: `pip install -r requirements.txt` then `streamlit run app.py`.
Tests: `python collect.py --offline tests/sample_products.json --date 2099-01-01` (then restore the data file) and `python tests/test_app.py`.
