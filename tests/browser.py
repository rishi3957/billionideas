"""Serve docs first. Pass a base URL to smoke-test a deployed copy too."""
import sys
import os
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright
base=sys.argv[1] if len(sys.argv)>1 else 'http://127.0.0.1:7410/'
with sync_playwright() as py:
 b=py.chromium.launch(executable_path=os.environ.get('CHROMIUM_BINARY'),args=['--no-sandbox'])
 c=b.new_context(viewport={'width':390,'height':844},accept_downloads=True)
 p=c.new_page()
 errors=[]
 p.on('pageerror',lambda error: errors.append(str(error)))
 assert p.goto(base,wait_until='domcontentloaded').ok
 p.locator('#cards .card').last.wait_for()
 hrefs=p.locator('#cards .card h2 a').evaluate_all('(els)=>els.map(e=>e.href)')
 assert len(hrefs)==len(set(hrefs))==50
 detail_links=p.get_by_role('link',name='Get details for').evaluate_all('(els)=>els.map(e=>e.href)'); assert set(detail_links)=={u+'#details' for u in hrefs}
 assert p.locator('#cards .revenue strong').count()==50
 p.locator('#find').fill('solarservice')
 assert p.locator('#cards .card:visible').count()==1
 p.locator('#find').fill('$$never$$')
 assert p.locator('#none').is_visible()
 p.locator('#find').clear()
 p.locator('#sort').select_option('revenue')
 values=p.locator('#cards .card').evaluate_all('(els)=>els.map(e=>Number(e.dataset.revenue))')
 assert values==sorted(values,reverse=True)
 for url in hrefs:
  res=p.goto(url,wait_until='domcontentloaded')
  assert res.ok,(url,res.status)
  p.wait_for_function("document.querySelector('#record-count').textContent==='2'")
  data=p.locator('#demo-data').evaluate('(x)=>JSON.parse(x.textContent)')
  assert p.locator('#rows tr').count()==2
  assert p.get_by_text('View primary source ↗').count()==1
  assert p.locator('#details').get_by_role('heading',name='Why they might pay').count()==1
  assert p.locator('#calc').inner_text().endswith('/mo')
  assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1'),url
  p.locator('#new').click()
  first=data['fields'][0][0]
  p.locator('#field-'+first).fill('QA-FICTION-TEST')
  p.get_by_role('button',name='Save record').click()
  p.wait_for_function("document.querySelector('#record-count').textContent==='3'")
  p.locator('#search').fill('QA-FICTION-TEST')
  assert p.locator('#rows tr').count()==1
  p.locator('#search').clear()
  p.locator('#flag').check()
  assert p.locator('#visible-count').inner_text()==str(p.locator('#rows .review').count())
  p.locator('#flag').uncheck()
  p.reload(wait_until='domcontentloaded')
  p.wait_for_function("document.querySelector('#record-count').textContent==='3'")
  p.get_by_role('button',name='Edit QA-FICTION-TEST').click()
  p.locator('#field-'+first).fill('QA-FICTION-EDIT')
  p.get_by_role('button',name='Save record').click()
  assert p.get_by_role('button',name='Edit QA-FICTION-EDIT').count()==1
  p.locator('#accounts').fill('0')
  assert p.locator('#calc').inner_text()=='₹0/mo'
 if errors: raise AssertionError(errors)
 p.goto(urljoin(base,'apps/linen-reconcile/'),wait_until='domcontentloaded')
 assert p.locator('#metric').inner_text()=='1'
 p.get_by_role('button',name='Edit Spruce Route').click()
 p.get_by_label('Pieces returned').fill('40')
 assert p.get_by_label('Items unmatched').input_value()=='0'
 p.get_by_role('button',name='Save record').click()
 assert p.locator('#metric').inner_text()=='0'
 with p.expect_download() as dl:
  p.locator('#export').click()
 assert dl.value.suggested_filename=='linen-reconcile-demo.csv'
 p.once('dialog',lambda d:d.accept())
 p.locator('#reset').click()
 assert p.locator('#record-count').inner_text()=='2'
 assert p.locator('#metric').inner_text()=='1'
 print('Passed: directory search/sort; 50 mobile URLs x load, edit, review filter, local persistence and revenue; linen arithmetic, CSV and reset.')
