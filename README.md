# Sales Pulse — AI-assisted Sales Insights Dashboard

A single-file, self-contained HTML dashboard built from `saas_sales_deals.csv` to help a sales manager quickly read performance by region, rep, and product, spot who needs attention, and pull a plain-language executive summary for the monthly report.

## What it does

- **Region / rep / product breakdowns** — ranked bar views, sorted high to low, with exact values always shown.
- **Metric switcher** — toggle between Revenue, Deals Closed, Avg Deal Size, and Win Rate; every chart, ranking, and the summary re-render against the selected metric.
- **Region and product filters** — narrow the whole dashboard (KPIs, charts, leaderboard, summary, table) to a subset of regions or products.
- **Top performer / needs-attention spotlight** — automatically calls out the best and weakest rep on the current metric, plus badges on the full leaderboard.
- **Auto-generated executive summary** — a short, plain-language readout (headline number, month-over-month trend, best/worst region, standout/lagging rep, open pipeline) computed live from the current filters, with a one-click "Copy" button for pasting into a report.
- **Monthly trend chart** and a full searchable/sortable deal-level table.
- **Light/dark theme**, responsive layout.

## Setup

No build step, no dependencies, no server required.

1. Clone the repo:
   ```bash
   git clone git@github.com:zemoon/Sales_performans_insight.git
   cd Sales_performans_insight
   ```
2. Open `dashboard.html` directly in any modern browser (double-click it, or `open dashboard.html` / `start dashboard.html`).

That's it — the dashboard is a single self-contained HTML file with the data already embedded, so there's nothing to install or run.

### Optional: verifying the aggregation logic

`aggregate.py` cross-checks the dashboard's numbers against the raw CSV. It only uses the Python standard library (Python 3.8+):

```bash
python3 aggregate.py
```

## Privacy

Everything is computed client-side in the browser from data embedded directly in the HTML file. There are no external API calls, no analytics, and no data leaves the page — it only ever reflects the uploaded spreadsheet.

## Files

- `dashboard.html` — the dashboard. Open it directly in any browser, or publish it wherever you'd host a static page.
- `saas_sales_deals.csv` — the source data (240 sample SaaS deals: region, rep, product, stage, deal value, discount, probability).
- `aggregate.py` — the Python script used to sanity-check the dashboard's aggregation logic against the raw CSV (revenue, deals closed, avg deal size, win rate, pipeline by region/rep/product/month).

## Regenerating with new data

Replace `saas_sales_deals.csv` with an updated export (same columns), then re-embed it into `dashboard.html`:

```bash
python3 -c "
import csv, json
with open('saas_sales_deals.csv') as f:
    rows = list(csv.DictReader(f))
deals = [{
    'id': r['Deal ID'], 'created': r['Created Date'], 'closed': r['Close Date'],
    'region': r['Region'], 'city': r['City'], 'rep': r['Sales Rep'], 'product': r['Product'],
    'stage': r['Stage'], 'listValue': float(r['List Deal Value (USD)']), 'discount': float(r['Discount (%)']),
    'netValue': float(r['Net Deal Value (USD)']), 'probability': float(r['Probability']),
    'weightedPipeline': float(r['Weighted Pipeline (USD)']),
} for r in rows]
print(json.dumps(deals, separators=(',', ':')))
" > deals.json

python3 -c "
tpl = open('dashboard.html', encoding='utf-8').read()
import re
data = open('deals.json', encoding='utf-8').read().replace('</script>', '<\\\\/script>')
out = re.sub(r'(<script id=\"deals-data\" type=\"application/json\">).*?(</script>)', lambda m: m.group(1) + data + m.group(2), tpl, flags=re.S)
open('dashboard.html', 'w', encoding='utf-8').write(out)
"
```
