from pathlib import Path
from html import escape
import json, re, shutil, math
ROOT=Path(__file__).resolve().parents[1]
D=ROOT/'docs'
D.mkdir(exist_ok=True)
def h(s): return escape(str(s),quote=True)
def money(n):
    s=str(n)
    return '₹'+(s if len(s)<=3 else re.sub(r'(?<=\d)(?=(\d\d)+$)',',',s[:-3])+','+s[-3:])
picks={'01':'Solar pick','13':'Factory pick','25':'Service pick','41':'Fastest to test'}
ideas=[]
for p in sorted((ROOT/'data').glob('*.json')):
    ideas.extend(json.loads(p.read_text()))
if len(ideas)!=50 or len({i['slug'] for i in ideas})!=50 or len({str(i['id']).zfill(2) for i in ideas})!=50: raise ValueError(f'Need 50 distinct ideas, got {len(ideas)}')
ideas.sort(key=lambda x: int(x['id']))
def layout(title,lead,content,prefix='./',app=False):
    return f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{h(lead)}"><meta name="theme-color" content="#0e1818"><title>{h(title)} · BillionIdeas</title><link rel="stylesheet" href="{prefix}style.css"><script src="{prefix}{'app' if app else 'directory'}.js" defer></script></head>
<body><a class="skip" href="#main">Skip to content</a><header class="top"><a class="brand" href="{prefix}"><span class="logo" aria-hidden="true">Bi</span> BillionIdeas</a><a href="{prefix}{'#budget' if not app else ''}">{'Budget playbook' if not app else 'All 50 demos'}</a></header><main id="main">{content}</main><footer>Made for exploration · India · Not a commercial service <a href="https://github.com/rishi3957/billionideas">Source on GitHub ↗</a></footer></body></html>'''
analysis={}
for line in (ROOT/'data'/'business-notes.tsv').read_text().splitlines():
    ix,pain,payment,test=line.split('\t')
    analysis[ix]=(pain,payment,test)
assert set(analysis)=={str(i).zfill(2) for i in range(1,51)}
cards=[]
cats={}
for i in ideas:
    idx=str(i['id']).zfill(2); i['id']=idx
    pain,payment,pilot_test=analysis[idx]
    for key in 'name slug category buyer pitch evidence source competitor competitorUrl wedge channel price pilotAccounts targetAccounts fields samples workflow'.split():
        if key not in i: raise ValueError((idx,key))
    assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',i['slug']) and i['price']>0
    assert all(i[key].startswith('https://') for key in ('source','competitorUrl'))
    assert len(i['fields'])>=4 and len(i['samples'])>=2
    fs={f[0]:f for f in i['fields']}
    assert len(fs)==len(i['fields']) and fs['status'][2]=='select' and i['workflow']['key'] in fs and all(s['status'] in fs['status'][3].split('|') for s in i['samples']),idx
    assert i['workflow']['type'] in ('due','balance','exception','capacity')
    i['targetAccounts']=math.ceil(1_000_000/i['price'])
    pilot=i['price']*i['pilotAccounts']; scale=i['price']*i['targetAccounts']
    cats[i['category']]=cats.get(i['category'],0)+1
    pick=f'<span class="pick">{picks[idx]}</span>' if idx in picks else ''
    cards.append(f'''<article class="card" data-category="{h(i['category'])}" data-revenue="{pilot}"><div class="cap"><span>{idx} / {h(i['category'])}</span>{pick}</div><h2><a href="./apps/{i['slug']}/">{h(i['name'])}</a></h2><p>{h(i['pitch'])}</p><div class="buyer">For {h(i['buyer'])}</div><div class="revenue"><strong>{money(pilot)}/mo</strong><span>{i['pilotAccounts']} paid accounts × {money(i['price'])} · pilot scenario</span></div><div class="card-bottom"><span>{i['targetAccounts']:,} accounts to ₹10L/mo</span><div class="card-actions"><a class="details-btn" href="./apps/{i['slug']}/#details" aria-label="Get details for {h(i['name'])}">Get details</a><a href="./apps/{i['slug']}/" aria-label="Open {h(i['name'])} demo">Open demo ↗</a></div></div></article>''')
    feedback=f'<p>{h(i["feedback"])}</p><a href="{h(i["feedbackUrl"])}" target="_blank" rel="noopener noreferrer">Read reported user friction ↗</a>' if i.get('feedback') else ''
    fields=[]
    for f in i['fields']:
        key,label,kind,*extra=f
        attrs=f'id="field-{h(key)}" name="{h(key)}"'
        if kind=='select':
            control=f'<select {attrs}>'+''.join(f'<option>{h(x)}</option>' for x in extra[0].split('|'))+'</select>'
        elif kind in ('text','date','time','number','datetime-local','month'):
            options=' maxlength="180"' if kind=='text' else ' step="any"' if kind=='number' else ''
            control=f'<input {attrs} type="{kind}"{options}'+(' required' if f==i['fields'][0] else '')+'>'
        else:
            control=f'<textarea {attrs} maxlength="400"></textarea>'
        fields.append(f'<label for="field-{h(key)}">{h(label)}{control}</label>')
    data=json.dumps(i,ensure_ascii=False).replace('<','\\u003c')
    headers=''.join(f'<th scope="col">{h(f[1])}</th>' for f in i['fields'])
    app=f'''<section class="hero compact"><div class="eyebrow"><a href="../../">Directory</a> / {idx} / {h(i['category'])}</div><h1>{h(i['name'])}</h1><p>{h(i['pitch'])}</p><div class="pills"><span>For {h(i['buyer'])}</span><span>Interactive prototype · fictional records only</span></div><div class="hero-ctas app-nav"><a href="#workspace">Try the demo ↓</a><a href="#details">Get details ↓</a></div></section>
    <div class="contentwrap"><section aria-label="Workspace" class="panel" id="workspace"><div class="panel-head"><div><div class="eyebrow">01 / Try the workflow</div><h2>Demo workspace</h2></div><button type="button" id="new" class="primary">+ Add record</button></div>
    <p class="quiet">Changes stay in this browser. No account, syncing, payments or external integrations. Don't enter real client or personal data.</p>
    <div class="metrics"><div><strong id="record-count">0</strong><span>Total records</span></div><div><strong id="metric">0</strong><span>{h(i['workflow']['label'])}</span></div><div><strong id="visible-count">0</strong><span>Showing now</span></div></div><p id="metric-rule" class="quiet metric-rule"></p>
    <form id="form" hidden><div class="form-head"><h3 id="form-title">Add record</h3><button type="button" id="cancel">Cancel</button></div><div class="formgrid">{''.join(fields)}</div><div class="actions"><button class="primary">Save record</button><button id="remove" type="button" hidden>Delete record</button></div></form>
    <div class="toolbar"><label>Search records<input id="search" placeholder="Search any field"></label><label>Status<select id="filter"><option value="">All statuses</option>{''.join(f'<option>{h(s)}</option>' for s in fs['status'][3].split('|'))}</select></label><label class="check"><input id="flag" type="checkbox"> Review only</label><button id="export">Export visible CSV</button><button id="reset">Reset demo</button></div>
    <div class="table-scroll" tabindex="0" aria-label="Records table"><table><thead><tr>{headers}<th scope="col">Actions</th></tr></thead><tbody id="rows"></tbody></table></div><p id="empty" hidden>No records match. Try clearing the filters or add a record.</p><p id="notice" class="quiet" role="status"></p><noscript>Enable JavaScript to try the demo.</noscript></section>
    <section class="panel" id="details"><div class="panel-head"><div><div class="eyebrow">02 / Business analysis</div><h2>Why {h(i['name'])} might work</h2></div><a href="#workspace">Try the demo ↑</a></div><p class="quiet">Desk research and proposed tests only. No customer interviews, paid customers, or proven market gap.</p><div class="notes"><div><h3>Customer pain</h3><p>{h(pain)}</p></div><div><h3>Why they might pay</h3><p>{h(payment)}</p></div><div><h3>How it could earn</h3><p>Test a {money(i['price'])}/month subscription per business. {i['pilotAccounts']} paid businesses would produce {money(pilot)}/month in gross revenue. That is not expected take-home income.</p><a href="#revenue">Run your numbers ↓</a></div><div><h3>Market today</h3><p>{h(i['evidence'])}</p><a href="{h(i['source'])}" target="_blank" rel="noopener noreferrer">View primary source ↗</a>{feedback}</div><div><h3>Existing alternative</h3><p>{h(i['competitor'])}</p><a href="{h(i['competitorUrl'])}" target="_blank" rel="noopener noreferrer">See the alternative ↗</a></div><div><h3>Potential gap</h3><p>{h(i['wedge'])}</p><small>Hypothesis, not a low-competition finding.</small></div><div><h3>Find the first buyers without ads</h3><p>{h(i['channel'])}</p></div><div><h3>What would convince us</h3><p>{h(pilot_test)}</p><small>Continue only if operators pay and return after the first month.</small></div></div></section>
    <section class="panel" id="revenue"><div class="eyebrow">03 / Revenue scenario</div><h2>What the numbers require</h2><p class="quiet">Hypothetical gross recurring revenue before tax, sales, support and churn. Current validated customers: 0. Actual revenue can be ₹0.</p><div class="metrics"><div><strong>{money(pilot)}/mo</strong><span>Pilot: {i['pilotAccounts']} accounts × {money(i['price'])}</span></div><div><strong>{money(scale)}/mo</strong><span>Scale: {i['targetAccounts']:,} accounts × {money(i['price'])}</span></div></div><div class="toolbar"><label>Monthly price per account (₹)<input id="price" type="number" min="0" max="1000000" step="1" value="{i['price']}"></label><label>Paying accounts<input id="accounts" type="number" min="0" max="1000000" step="1" value="{i['pilotAccounts']}"></label><p class="estimate">Gross MRR <output id="calc" for="price accounts">{money(pilot)}</output></p></div></section></div>
    <script type="application/json" id="demo-data">{data}</script>'''
    path=D/'apps'/i['slug']; path.mkdir(parents=True,exist_ok=True)
    (path/'index.html').write_text(layout(i['name'],i['pitch'],app,'../../',True))
options=''.join(f'<option value="{h(c)}">{h(c)} ({n})</option>' for c,n in sorted(cats.items()))
dirbody=f'''<section class="hero"><div class="eyebrow">India · Bootstrapped B2B · Experiment library</div><div class="hero-grid"><div><h1>Find a small problem<br><em>worth solving.</em></h1><p>50 working demos for overlooked business workflows. Open a demo, check the evidence and competition, and see what the revenue math actually requires.</p><div class="hero-ctas"><a class="primary" href="#ideas">Explore 50 demos ↓</a><a href="#budget">How to test on ₹0 →</a></div></div><aside class="tally"><span>THE FIRST MILESTONE</span><strong>3</strong><p>paying businesses before paid ads.</p><div><span>50 distinct demos</span><span>₹0 spent on ads</span></div></aside></div></section>
<div class="contentwrap"><section class="budget panel" id="budget"><div class="eyebrow">Founder playbook</div><h2>Pick one. Keep your cash.</h2><div class="notes"><div><h3>1. Start close to buyers</h3><p>Start with Draw Rescue if you can show it to a badminton organizer this week. SolarService has stronger sector evidence, and Linen Reconcile has a clear before-and-after count.</p></div><div><h3>2. Validate at ₹0</h3><p>Ask 10 operators to show how they handled their last problem. Demo one workflow. Seek 3 paid four-week pilots before spending on ads. Compare time saved and renewals.</p></div><div><h3>3. Don't confuse math with demand</h3><p>Each estimate is an unvalidated price × paying businesses, not take-home income or a forecast. At ₹4,000 per month, ₹10 lakh needs 250 accounts; ₹1 crore needs 2,500. No established acquisition cost, retention or profitability.</p></div></div><p class="quiet">Competition links are starting points, not a complete market map. Sources show underlying workflows or pain, not necessarily demand for this software. The demos are public, sample-only and have no commerce or real accounts. GitHub Pages is <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits">for the demo, not a commercial SaaS host</a>.</p></section>
<section id="ideas"><div class="panel-head"><div><div class="eyebrow">Directory</div><h2>50 ideas to explore</h2></div><p class="quiet" id="count" aria-live="polite">50 demos</p></div><div class="toolbar"><label>Search ideas<input id="find" placeholder="e.g. solar, factory, invoicing"></label><label>Category<select id="category"><option value="">All categories</option>{options}</select></label><label>Sort<select id="sort"><option value="default">Directory order</option><option value="revenue">Pilot revenue high to low</option></select></label></div>
<div id="cards" class="cards">{''.join(cards)}</div><p id="none" hidden>No demos match your filters.</p></section></div>'''
(D/'index.html').write_text(layout('50 ideas, 50 demos','50 Indian business workflows with interactive prototypes, research and revenue scenarios.',dirbody))
(D/'.nojekyll').touch()
for n in ('style.css','app.js','directory.js'):
    shutil.copyfile(ROOT/'src'/n,D/n)
print(f'Built {len(ideas)} individual demo URLs in {len(cats)} categories')
