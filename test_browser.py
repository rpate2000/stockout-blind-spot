import os
from pathlib import Path
from playwright.sync_api import sync_playwright
import csv
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_BIN'),args=['--no-sandbox','--disable-dev-shm-usage'])
 for w in (320,390,1440):
  page=b.new_page(viewport={'width':w,'height':840},reduced_motion='reduce',accept_downloads=True)
  logs=[];page.on('pageerror',lambda e:logs.append(str(e)))
  page.goto((Path(__file__).parent/'index.html').resolve().as_uri())
  assert page.get_by_role('heading',name='What changed?',exact=True).is_visible()
  assert '771,070' in page.locator('#metrics').inner_text()
  assert 'none'==page.locator('svg').evaluate('el=>getComputedStyle(el).animationName')
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  if w in (390,1440):page.screenshot(path=str(Path(__file__).parent.parent/f'stockout-{w}.png'))
  page.select_option('#region','1')
  assert 'Scope change' in page.locator('#change').inner_text()
  assert '771,070' in page.locator('#metrics').inner_text()
  page.select_option('#method','1')
  assert 'Scenario change' in page.locator('#change').inner_text()
  page.select_option('#interval','1');page.select_option('#family','3');page.select_option('#period','2');page.select_option('#severity','2')
  assert 'Scope change' in page.locator('#change').inner_text()
  assert page.locator('#trace svg').is_visible()
  page.get_by_text('Daily values and evidence').click()
  with page.expect_download() as dl:page.get_by_role('button',name='Export daily CSV').click()
  with open(dl.value.path()) as f:r=list(csv.DictReader(f))
  assert len(r)==42
  assert sum(int(x['at_cap_rows']) for x in r)==page.evaluate('current.reduce((a,r)=>a+r[1],0)')
  first=page.locator('#rows tr').first.locator('td').all_text_contents()
  assert [int(x.replace(',','')) for x in first]==list(map(int,list(r[0].values())[:7]))
  page.locator('#reset').focus();page.keyboard.press('Enter')
  assert 'Reset to baseline' in page.locator('#change').inner_text()
  assert '771,070' in page.locator('#metrics').inner_text()
  assert not logs,logs
  print(w,'px passed baseline, six inputs, combined SVG/evidence/CSV, keyboard reset, reduced motion')
  page.close()
 b.close()
