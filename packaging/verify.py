"""Test the packaged Windows files, using only local content and a simulated browser launch."""
from pathlib import Path
import hashlib
import io
import os
import shutil
import subprocess
import tempfile
import zipfile
import fitz
from playwright.sync_api import sync_playwright

from build import WORK, OUT, FILES, JS, NAME, EXE, DEMO, GUIDE, START, SCRIPT, HELP, BUNDLE, NO_WIN, VER

def batch(root, arg='', expected=0):
    # Execute the literal packaged filename from cmd, with delayed expansion disabled.
    cmd=[str(Path(os.environ['SystemRoot'])/'System32'/'cmd.exe'),'/d','/v:off','/c',START]
    if arg:cmd.append(arg)
    check=subprocess.run(cmd,cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT,timeout=25,creationflags=NO_WIN)
    assert check.returncode==expected,(check.returncode,check.stdout.decode('gb18030','replace'))

def inspect(root):
    assert {file.relative_to(root) for file in root.rglob('*') if file.is_file()}==set(BUNDLE)
    assert all((root/p).read_bytes()==(FILES/p).read_bytes() for p in BUNDLE)
    assert (root/SCRIPT).read_bytes()==JS.read_bytes()
    assert (root/EXE).read_bytes()[:2]==b'MZ'
    assert (root/START).read_bytes().count(b'\r\n')>=10
    assert 'Haida.exe' in (root/HELP).read_text('utf-8-sig')
    with fitz.open(root/GUIDE) as pdf:
        assert len(pdf)==6
        assert sorted(link['page'] for link in pdf[0].get_links())==[1,2,3,4,5]
        assert [link['uri'] for link in pdf[5].get_links()]==['https://jxgl.hainanu.edu.cn/jsxsd/framework/xsMainV.htmlx']
        assert sum(len(p.get_images()) for p in pdf)>=8
        assert all(len(p.get_text())>280 for p in pdf)
        assert '确认自动选课' in pdf[1].get_text().replace(' ','').replace('\n','')
        assert all(len(p.search_for(VER))>0 for p in pdf)
    print('ZIP, PDF (6 pages, 5 bookmarks, one school URL), UTF-8, EXE, script and BAT checked.')
    subprocess.run([str(root/EXE),'--check'],cwd=WORK,timeout=20,check=True,creationflags=NO_WIN)
    batch(root,'--check')
    print('Release EXE and BAT self-check both passed in a Chinese path with spaces.')
    stub=root.parent/'入口回放 test'
    stub.mkdir()
    shutil.copyfile(root/START,stub/START)
    shutil.copyfile(WORK/'TestUI.exe',stub/EXE)
    # The test binary is built from the same launcher, replacing outgoing calls with a recorder.
    batch(stub)
    assert (stub/'open-target.txt').read_text('utf-8-sig')=='--new-tab "https://jxgl.hainanu.edu.cn/jsxsd/framework/xsMainV.htmlx"'
    batch(stub,'--check',11)
    print('Default BAT path emitted only the approved portal in the test build, incomplete installation detected.')

def demo(root):
    with sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',headless=True)
        page=browser.new_page(viewport={'width':1440,'height':900},locale='zh-CN')
        errors=[]
        network=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        def route(r):
            if r.request.url.startswith('file:///'):return r.continue_()
            network.append(r.request.url)
            return r.abort()
        page.route('**/*',route)
        page.set_default_timeout(16000)
        page.goto((root/DEMO).as_uri())
        def button(q):page.locator(q).click()
        assert VER in page.locator('summary').inner_text()
        assert page.locator('#fast').is_checked() and not page.locator('#auto').is_checked()
        assert page.locator('#seconds').input_value()=='2'
        page.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:s=>window.testScript=s}})")
        button('#copy')
        assert page.evaluate('window.testScript')==JS.read_text('utf-8-sig')
        for q,keyword in [('#publicScope','世界史'),('#majorScope','DES01')]:
            page.locator('#keyword').fill(keyword)
            button(q);button('#items button:first-child')
            if keyword=='世界史':button('#more')
        assert page.locator('#queue article').count()==2
        button('#toQueue');button('#preview')
        page.get_by_text('只查一轮已结束',exact=False).wait_for(timeout=26000)
        assert page.evaluate('clicks===0 && done.size===0')
        assert '未提交选课' in page.locator('output').inner_text()
        button('#batch');button('#batchYes')
        page.get_by_text('所有课程均收到成功或已选提示',exact=False).wait_for(timeout=38000)
        assert page.evaluate("clicks===2 && done.has('HIS03') && done.has('DES01')")
        page.reload()
        button('#gateReopen')
        for q,w in [('@public','HIS03'),('@major','工业设计')]:
            page.locator('#planWord').fill(w)
            page.locator('#area').select_option(q)
            button('#addPlan')
        page.locator('#mode').select_option('ordered')
        page.locator('#when').evaluate("e=>{e.value=new Date(Date.now()+28800000+5500).toISOString().slice(0,19);e.dispatchEvent(new Event('input',{bubbles:true}))}")
        button('#arm');button('#commit')
        page.locator('#cancel').wait_for(state='visible')
        assert page.evaluate('clicks===0 && queries===0')
        page.get_by_text('所有课程均收到成功或已选提示',exact=False).wait_for(timeout=38000)
        assert page.evaluate("clicks===2 && done.has('HIS03') && done.has('DES01')")
        print('Scheduled practice: countdown, exact course name and code, two successful simulated selections.')
        assert not errors and not network,(errors,network)
        print('Extracted demo: 2 targets, 0 selections during preview, 2 simulated successes, 0 outgoing requests.')
        browser.close()

if __name__=='__main__':
    zip_file=OUT/(NAME+'.zip')
    WORK.mkdir(parents=True,exist_ok=True)
    folder=Path(tempfile.mkdtemp(prefix='解压验收 & 本机 ',dir=WORK))
    with zipfile.ZipFile(zip_file) as z:
        assert z.testzip() is None
        assert sorted(z.namelist())==sorted(NAME+'/'+p.as_posix() for p in BUNDLE)
        z.extractall(folder)
    root=folder/NAME
    inspect(root)
    demo(root)
    print('PASS archive',hashlib.sha256(zip_file.read_bytes()).hexdigest())
