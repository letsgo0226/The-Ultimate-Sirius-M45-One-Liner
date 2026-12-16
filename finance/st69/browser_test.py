"""Local-only acceptance test. Requires Playwright and Chromium on test host."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,platform,os,json,runpy,shutil,tempfile
if not __debug__:raise SystemExit(1)
verify=runpy.run_path('customer_check.py')['verify']
with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    engine=sys.argv[1] if len(sys.argv)>1 else 'chromium'
    if engine not in ('chromium','webkit','firefox'):raise ValueError(engine)
    opts={'chromium_sandbox':True} if engine=='chromium' else {}
    if os.getenv('CSV_BROWSER'):opts['executable_path']=os.environ['CSV_BROWSER']
    browser=getattr(pw,engine).launch(**opts)
    for width in [360,390,768,1280]:
        ctx=browser.new_context(offline=True,viewport={'width':width,'height':844})
        p=ctx.new_page()
        p.set_default_timeout(4000)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.on('request',lambda r:errors.append(r.url) if r.url.startswith('http') else None)
        p.goto(Path('CSV-Review.html').resolve().as_uri())
        p.click('#demo')
        p.wait_for_selector('#save:enabled')
        assert p.locator('tbody tr').count()==3
        assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        p.click('#lang')
        p.wait_for_selector('#save:enabled')
        assert '3 differences' in p.inner_text('#status')
        for f,n in [('claims.csv',3),('corrected.csv',0)]:
            p.set_input_files('#rows','rows.csv')
            p.set_input_files('#claims',f)
            p.wait_for_selector('#save:enabled')
            with p.expect_download() as dl:p.click('#save')
            out=Path(tmp)/'receipt.json'
            dl.value.save_as(out)
            assert verify(['rows.csv',f,out])==n
        for data,reason in [(b'A,A,01','integer'),(b'A,A,1\nA,B,1','Duplicate'),(b'=X,B,1','identifiers'),(b'X,B,1\n'*5001,'5000'),(b'x'*250001,'large')]:
            p.set_input_files('#rows',{'name':'invalid.csv','mimeType':'text/csv','buffer':b'id,group,cents\n'+data})
            p.wait_for_selector('#status.bad')
            assert reason in p.inner_text('#status') and p.is_disabled('#save')
        p.set_input_files('#rows',{'name':'中文.csv','mimeType':'text/csv','buffer':b'\xef\xbb\xbf'+Path('rows.csv').read_bytes().replace(b'\n',b'\r\n')})
        p.wait_for_selector('#save:enabled')
        assert '0 differences' in p.inner_text('#status')
        p.click('#reset')
        assert p.is_disabled('#save') and not errors,errors
        print('PASS offline',platform.system(),engine,browser.version,width,'zh-Hant/en, receipts, diagnostics, BOM/CRLF and reset')
        ctx.close()
    browser.close()
