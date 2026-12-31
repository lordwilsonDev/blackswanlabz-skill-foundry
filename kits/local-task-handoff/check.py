from playwright.sync_api import sync_playwright
from pathlib import Path
import os,tempfile
os.chdir(Path(__file__).resolve().parent)
private=tempfile.TemporaryDirectory()
copy=Path(private.name)/'saved.json'
import json
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('BROWSER_PATH'))
 p=b.new_page();p.on('pageerror',lambda e:print('ERROR',e));p.goto(Path('index.html').resolve().as_uri())
 p.click('#demo')
 def run():
  p.check('#clear');p.click('#make');return p.input_value('#prompt')
 s=run();print(p.inner_text('#notice'));assert 'M7' in s and '5 pallets' not in s and 'Clerk A' not in s
 with p.expect_download() as d:p.click('#save')
 d.value.save_as(copy)
 p.select_option('#task','1');p.fill('#name','Other');p.select_option('#task','0');assert run()==s
 p.fill('#instructions','revised');assert not run()
 p.set_input_files('#file',copy);p.wait_for_timeout(200);assert run()==s
 p.fill('#expiry','2020-01-01');p.fill('#approved',p.input_value('#version'));assert not run()
 p.check('#restricted');assert not run()
 t=json.load(open(copy))['tasks'][0];h=dict(meta={'manager':'Manager'},tasks=[dict(t,sheet=t,review=dict(by='A',date='2026-01-01',version='1'),owner='Owner',approved=True,practice={'key':'SECRET'})]+[{}]*9)
 p.evaluate('(h)=>manager({schema:1,role:"Manager",packetType:"role-filtered",handoffs:[h]})',h)
 assert p.input_value('#lead')=='Owner' and not p.input_value('#criteria')
 print('PASS')
