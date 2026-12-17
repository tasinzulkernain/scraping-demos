# Scraping demos with ScrapingBee

Two small, ready-to-run scrapers built on the [ScrapingBee](https://www.scrapingbee.com/) API:

1. **Google rank tracker**: see where your keywords rank on Google today, saved as CSV.
2. **Price and stock tracker**: collect product prices and stock from shop pages, keep a history and list what changed since the last run.

ScrapingBee handles proxies, headless browsers and blocking for you, so the scripts stay short.

## Try it free

ScrapingBee gives you **1,000 free API credits** when you sign up, no card needed. That is enough to run both demos many times.

1. Sign up at [scrapingbee.com](https://www.scrapingbee.com/) and copy your API key from the dashboard.
2. Save it where the scripts can find it (the key is never printed or committed):

```
mkdir -p ~/.config/scrapingbee
echo "YOUR_API_KEY" > ~/.config/scrapingbee/key
```

Or set `SCRAPINGBEE_API_KEY` in your environment instead.

3. Install the only dependency:

```
pip install requests
```

## 1. Google rank tracker

```
python3 serp_tracker.py "web scraping api" "price monitoring tool" --country us --results 10
```

Output:
- `output/serp_<date>.csv`: keyword, position, title, domain and URL for each result
- `output/serp_history.csv`: every run appended, so you can chart rankings over time

## 2. Price and stock tracker

Shops are defined in `targets.json`: a page URL plus CSS selectors for the product name, price, stock and link. The included example uses [books.toscrape.com](https://books.toscrape.com/), a site made for practising scraping.

```
python3 price_tracker.py
```

Output:
- `output/prices_history.csv`: every product from every run
- `output/changes_<date>.csv`: new products and any price or stock changes since the last run

Run it daily with cron and you have a simple price monitor:

```
0 8 * * * cd /path/to/scraping-demos && python3 price_tracker.py
```

To add your own shop, copy the example in `targets.json`, change the URL and the selectors. Add `"render_js": true` for pages that build their content with JavaScript, or `"premium_proxy": true` for harder sites.

## Notes

Only collect publicly available data and respect each website's terms of service.

Built by [Zulkernain Tasin](https://me.nain.lt). Need data from a website? [Hire me on Upwork](https://www.upwork.com/freelancers/~01245ff662398f22a3).
