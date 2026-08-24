import csv, json, statistics
from collections import defaultdict, OrderedDict

with open('saas_sales_deals.csv') as f:
    rows = list(csv.DictReader(f))

for r in rows:
    r['Net Deal Value (USD)'] = float(r['Net Deal Value (USD)'])
    r['List Deal Value (USD)'] = float(r['List Deal Value (USD)'])
    r['Weighted Pipeline (USD)'] = float(r['Weighted Pipeline (USD)'])
    r['Discount (%)'] = float(r['Discount (%)'])
    r['Probability'] = float(r['Probability'])

WON = 'Closed Won'
LOST = 'Closed Lost'
OPEN_STAGES = {'Qualified','Proposal','Negotiation'}

def agg_by(key):
    groups = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    out = OrderedDict()
    for k, rs in groups.items():
        won = [r for r in rs if r['Stage']==WON]
        lost = [r for r in rs if r['Stage']==LOST]
        openr = [r for r in rs if r['Stage'] in OPEN_STAGES]
        revenue = sum(r['Net Deal Value (USD)'] for r in won)
        deals_closed = len(won)
        avg_deal = revenue/deals_closed if deals_closed else 0
        win_rate = deals_closed/(deals_closed+len(lost)) if (deals_closed+len(lost))>0 else None
        pipeline = sum(r['Weighted Pipeline (USD)'] for r in openr)
        avg_discount = statistics.mean([r['Discount (%)'] for r in won]) if won else 0
        out[k] = {
            'name': k,
            'revenue': round(revenue,2),
            'dealsClosed': deals_closed,
            'avgDealSize': round(avg_deal,2),
            'winRate': round(win_rate,4) if win_rate is not None else None,
            'pipeline': round(pipeline,2),
            'openDeals': len(openr),
            'lostDeals': len(lost),
            'avgDiscount': round(avg_discount,2),
            'totalDeals': len(rs),
        }
    return out

by_region = agg_by('Region')
by_rep = agg_by('Sales Rep')
by_product = agg_by('Product')

# rep -> region mapping (each rep tends to sit in one region mostly; take mode)
rep_region = {}
for r in rows:
    rep_region.setdefault(r['Sales Rep'], defaultdict(int))
    rep_region[r['Sales Rep']][r['Region']] += 1
rep_primary_region = {rep: max(regs.items(), key=lambda x: x[1])[0] for rep, regs in rep_region.items()}
for rep, v in by_rep.items():
    v['region'] = rep_primary_region.get(rep)

# monthly trend (closed won, by close month)
monthly = defaultdict(lambda: {'revenue':0.0,'dealsClosed':0})
for r in rows:
    if r['Stage']==WON:
        m = r['Close Date'][:7]  # YYYY-MM
        monthly[m]['revenue'] += r['Net Deal Value (USD)']
        monthly[m]['dealsClosed'] += 1
monthly_sorted = OrderedDict(sorted(monthly.items()))
monthly_out = [{'month':k, 'revenue':round(v['revenue'],2), 'dealsClosed':v['dealsClosed']} for k,v in monthly_sorted.items()]

# overall KPIs
won_rows = [r for r in rows if r['Stage']==WON]
lost_rows = [r for r in rows if r['Stage']==LOST]
open_rows = [r for r in rows if r['Stage'] in OPEN_STAGES]
total_revenue = sum(r['Net Deal Value (USD)'] for r in won_rows)
total_deals_closed = len(won_rows)
overall_avg_deal = total_revenue/total_deals_closed if total_deals_closed else 0
overall_win_rate = total_deals_closed/(total_deals_closed+len(lost_rows)) if (total_deals_closed+len(lost_rows))>0 else None
total_pipeline = sum(r['Weighted Pipeline (USD)'] for r in open_rows)

kpis = {
    'totalRevenue': round(total_revenue,2),
    'dealsClosed': total_deals_closed,
    'avgDealSize': round(overall_avg_deal,2),
    'winRate': round(overall_win_rate,4),
    'openPipeline': round(total_pipeline,2),
    'openDeals': len(open_rows),
    'lostDeals': len(lost_rows),
    'totalDeals': len(rows),
}

# raw deal-level rows (trimmed) for table/detail view + city info
deals_out = []
for r in rows:
    deals_out.append({
        'id': r['Deal ID'],
        'created': r['Created Date'],
        'closed': r['Close Date'],
        'region': r['Region'],
        'city': r['City'],
        'rep': r['Sales Rep'],
        'product': r['Product'],
        'stage': r['Stage'],
        'listValue': r['List Deal Value (USD)'],
        'discount': r['Discount (%)'],
        'netValue': r['Net Deal Value (USD)'],
        'probability': r['Probability'],
        'weightedPipeline': r['Weighted Pipeline (USD)'],
    })

data = {
    'kpis': kpis,
    'byRegion': list(by_region.values()),
    'byRep': list(by_rep.values()),
    'byProduct': list(by_product.values()),
    'monthly': monthly_out,
    'deals': deals_out,
    'meta': {
        'source': 'saas_sales_deals.csv',
        'rowCount': len(rows),
        'dateRangeCreated': [min(r['Created Date'] for r in rows), max(r['Created Date'] for r in rows)],
        'dateRangeClosed': [min(r['Close Date'] for r in rows), max(r['Close Date'] for r in rows)],
    }
}

with open('data.json','w') as f:
    json.dump(data, f)

print(json.dumps(kpis, indent=2))
print('\nRegions:', [ (v['name'], v['revenue'], v['dealsClosed'], v['winRate']) for v in by_region.values()])
print('\nTop reps by revenue:')
for v in sorted(by_rep.values(), key=lambda x:-x['revenue'])[:5]:
    print(' ', v['name'], v['region'], v['revenue'], v['dealsClosed'], v['winRate'])
print('\nBottom reps by revenue (with >=1 deal):')
for v in sorted(by_rep.values(), key=lambda x:x['revenue'])[:5]:
    print(' ', v['name'], v['region'], v['revenue'], v['dealsClosed'], v['winRate'])
print('\nProducts:')
for v in sorted(by_product.values(), key=lambda x:-x['revenue']):
    print(' ', v['name'], v['revenue'], v['dealsClosed'], v['winRate'])
