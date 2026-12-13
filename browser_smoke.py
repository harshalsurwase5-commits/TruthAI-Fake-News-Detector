"""Optional UI tests: pip install playwright; python -m playwright install chromium.
Start the server separately (python launch.py --no-browser), then run:
  python tests/browser_smoke.py --url http://127.0.0.1:8000
--bridge uses inline copies of the actual assets and an HTTP fetch bridge when browser
network navigation is blocked. Its storage shim is explicitly not a browser storage test.
"""
import argparse, base64, json, re, urllib.request, urllib.error
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser();p.add_argument('--url',default='http://127.0.0.1:8000');p.add_argument('--bridge',action='store_true');p.add_argument('--chromium');p.add_argument('--screenshots',type=Path);a=p.parse_args();screens=a.screenshots
    if screens:screens.mkdir(parents=True,exist_ok=True)
    def req(url,opts):
        body=opts.get('body');request=urllib.request.Request(a.url.rstrip('/')+url,data=body.encode() if body else None,headers=opts.get('headers',{}),method=opts.get('method','GET'))
        try:
            with urllib.request.urlopen(request,timeout=10) as r:return {'ok':True,'data':json.load(r)}
        except urllib.error.HTTPError as e:return {'ok':False,'data':json.load(e)}
    with sync_playwright() as pw:
        kwargs={'headless':True,'args':['--no-sandbox','--disable-dev-shm-usage']}
        if a.chromium:kwargs['executable_path']=a.chromium
        b=pw.chromium.launch(**kwargs);page=b.new_page(viewport={'width':1440,'height':1050});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        if a.bridge:
            page.expose_function('truthFetch',req);h=(ROOT/'frontend/index.html').read_text(encoding='utf-8');h=re.sub(r'<link rel="(?:icon|stylesheet)"[^>]*>|<script src="/app.js" defer></script>','',h);h=h.replace('src="/favicon.svg"','src="data:image/svg+xml;base64,'+base64.b64encode((ROOT/'frontend/favicon.svg').read_bytes()).decode()+'"')
            page.set_content(h);page.add_style_tag(content=(ROOT/'frontend/style.css').read_text(encoding='utf-8'));page.evaluate('() => {window.fetch=async(u,o={})=>{const r=await window.truthFetch(u,o);return {ok:r.ok,json:async()=>r.data}};const m=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v),removeItem:k=>m.delete(k)}});}');page.add_script_tag(content=(ROOT/'frontend/app.js').read_text(encoding='utf-8'))
        else:page.goto(a.url,wait_until='networkidle')
        def shot(name):
            if screens:page.screenshot(path=str(screens/(name+'.png')),full_page=True)
        page.wait_for_function("document.querySelector('#engine').textContent==='Model engine online'");shot('home');print('PASS engine startup and input interface')
        page.locator('#news').fill('too short');page.locator('#submit').click();page.locator('#error').wait_for(state='visible');print('PASS validation feedback')
        page.locator('[data-sample="mixed"]').click();page.locator('#save').check();page.locator('#submit').click();page.locator('#result-content').wait_for(state='visible');assert page.locator('#verdict-title').inner_text()=='Reference contradiction';assert page.locator('.node').count()==10;page.locator('[data-node="claim-2"]').click();assert 'NASA' in page.locator('#detail').inner_text();assert 'CONTRADICTED' in page.locator('#detail').inner_text();shot('claim-tree');print('PASS mixed result, clickable claim tree and source-backed explanation')
        initial=page.locator('#resetzoom').inner_text();page.locator('#zoomin').click();assert page.locator('#resetzoom').inner_text()!=initial;page.locator('#resetzoom').click();print('PASS graph zoom controls')
        page.locator('[data-tab="verify"]').click();assert page.locator('#verify-panel a').count()>=4;shot('verification');print('PASS verification links')
        page.locator('[data-view="history"]').click();assert page.locator('.history-card').count()==1;page.locator('#clear-history').click();assert page.locator('.history-card').count()==0;print('PASS history operations'+(' (storage shim)' if a.bridge else ''))
        page.locator('[data-view="workspace"]').click();page.locator('#save').uncheck();page.locator('[data-sample="model"]').click();page.locator('#submit').click();page.locator('#result-content').wait_for(state='visible');page.locator('[data-tab="signals"]').click();assert page.locator('#featurepanel .factor').count()>0;shot('model-signals');print('PASS live statistical inference and term contributions')
        page.locator('[data-view="model"]').click();assert '62.5%' in page.locator('#model-content').inner_text();shot('evaluation');print('PASS actual benchmark model card')
        page.locator('#theme').click();assert page.locator('body').evaluate("e=>e.classList.contains('light')");page.locator('#theme').click();print('PASS theme toggle')
        page.locator('[data-view="workspace"]').click();page.set_viewport_size({'width':390,'height':844});shot('mobile');assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth+2');print('PASS mobile viewport width')
        assert not errors,errors;print('PASS no JavaScript page exceptions');b.close()
if __name__=='__main__':main()
