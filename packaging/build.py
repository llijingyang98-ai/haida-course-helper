"""Build the portable Windows kit outside of the source tree. Run with Python on Windows."""
from pathlib import Path
import hashlib
import os
import shutil
import subprocess
import sys
import zipfile
import tempfile
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
VER = '2.5.1'
NAME = '海大选课助手-'+VER+'-Windows'
WORK = Path(os.environ.get('KIT_TEMP', str(Path(tempfile.gettempdir())/('HaidaKit-'+VER.replace('.',''))))).resolve()
OUT = Path(os.environ.get('KIT_OUT', str(ROOT.parent/'海大选课助手'))).resolve()
FILES = WORK/NAME
JS = ROOT/'haida.user.js'
DEMO = '离线演练.html'
GUIDE = '图文教程.pdf'
EXE = 'Haida.exe'
START = '一键运行.bat'
HELP = '使用说明.txt'
SCRIPT = Path('油猴脚本')/JS.name
BUNDLE = [Path(n) for n in (EXE, START, HELP, GUIDE, DEMO, SCRIPT)]
CSC = Path(os.environ['SystemRoot'])/'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
NO_WIN = subprocess.CREATE_NO_WINDOW

def sha(data):
    return hashlib.sha256(data).hexdigest()

def run(cmd, *, cwd=WORK):
    result=subprocess.run([str(i) for i in cmd], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          timeout=65, creationflags=NO_WIN)
    if result.stdout: print(result.stdout.decode('gb18030','replace').strip()[:900])
    result.check_returncode()
    return result

def setup():
    from manual import quick_start
    assert ('// @version      '+VER+'\n') in JS.read_text('utf-8-sig')
    assert not WORK.is_relative_to(ROOT) and not OUT.is_relative_to(ROOT)
    for folder in [WORK, OUT, FILES, FILES/SCRIPT.parent]:
        folder.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(JS, FILES/SCRIPT)
    shutil.copyfile(ROOT/'demo.html', FILES/DEMO)
    (FILES/START).write_bytes((HERE/'start.bat').read_text('ascii').strip().replace('\n','\r\n').encode('ascii')+b'\r\n')
    (FILES/HELP).write_bytes(quick_start(VER).replace('\n','\r\n').encode('utf-8-sig'))
    shutil.copyfile(FILES/DEMO,WORK/DEMO)
    if not (WORK/GUIDE).exists():
        (WORK/GUIDE).touch()

def icon():
    image = Image.new('RGBA',(512,512),(0,0,0,0))
    g = ImageDraw.Draw(image)
    g.rounded_rectangle((5,5,506,506),radius=117,fill='#10363F')
    g.rounded_rectangle((82,116,430,421),radius=56,fill='#EBFAF3')
    for x in [160,352]:
        g.rounded_rectangle((x-19,78,x+19,159),radius=19,fill='#78D9B8')
    g.rounded_rectangle((126,191,386,215),radius=12,fill='#08756C')
    g.line([(184,303),(232,350),(328,255)],fill='#006D64',width=35,joint='curve')
    for x,y in [(184,303),(232,350),(328,255)]:
        g.ellipse((x-17,y-17,x+17,y+17),fill='#006D64')
    image.save(WORK/'app.ico',sizes=[(n,n) for n in [16,24,32,48,64,128,256]])

def compile_launcher():
    icon()
    common=[CSC,'/nologo','/target:winexe','/platform:anycpu','/optimize+','/debug-','/codepage:65001',
            '/win32icon:app.ico','/win32manifest:'+str(HERE/'Launcher.manifest.xml'),
            '/reference:System.Drawing.dll','/reference:System.Windows.Forms.dll',
            '/resource:'+str(JS)+',haida.user.js']
    run(common+['/out:'+str(FILES/EXE),HERE/'Launcher.cs'])
    run(common+['/define:KIT_TEST','/out:TestUI.exe',HERE/'Launcher.cs',HERE/'TestRecord.cs'])
    run([WORK/'TestUI.exe','--render'])
    assert (WORK/'launcher.png').stat().st_size>15000
    assert 'KIT_TEST' not in (FILES/EXE).read_bytes().decode('latin1')
    print('Compiled launcher. Four UI targets checked against an offline sink.')

def opening_screens(browser):
    # All school lookalikes and requests are local test fixtures.
    sys.path.insert(0,str(ROOT))
    from test_entry import Session
    ex=Session(browser,scale=2)
    ex.go()
    ex.read()
    ex.subject('HIS03','@public','唐老师','01')
    ex.subject('工业设计','@major','齐老师','01')
    ex.el('#mode').select_option('ordered')
    ex.el('#planWord').evaluate('e=>e.blur()')
    ex.el('details').screenshot(path=WORK/'early.png',animations='disabled')
    ex.arm('ordered')
    ex.el('#countdown').screenshot(path=WORK/'timer.png',animations='disabled')
    ex.click('#cancel')
    assert ex.el('#commit').is_hidden() and not ex.events()
    ex.finish()

def assets(browser):
    opening_screens(browser)
    page=browser.new_page(viewport={'width':1500,'height':1500},device_scale_factor=2,locale='zh-CN')
    page.set_default_timeout(8000)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.route('**/*',lambda r:r.continue_() if r.request.url.startswith('file:///') else r.abort())
    page.goto((FILES/DEMO).as_uri())
    def snap(key,selector):
        page.locator(selector).screenshot(path=WORK/(key+'.png'), animations='disabled')
    def click(selector):
        page.locator(selector).click()
    def find(key,which):
        page.locator('#keyword').fill(key)
        click(which)
        page.locator('#items button').first.wait_for(state='visible')
    snap('lookup','#lookup')
    find('世界史','#publicScope')
    snap('public','#browse')
    click('#items button:first-child')
    click('#more')
    find('DES01','#majorScope')
    click('#items button:first-child')
    click('#toQueue')
    assert page.locator('#queue article').count()==2
    assert '世界史' in page.locator('#queue').inner_text() and '工业设计' in page.locator('#queue').inner_text()
    snap('queue','#queue')
    snap('actions','#queueActions')
    snap('settings','#settings')
    click('#preview')
    page.get_by_text('只查一轮已结束',exact=False).wait_for(timeout=25000)
    assert page.evaluate('clicks===0')
    snap('preview','#queue')
    snap('preview_msg','output')
    click('#batch')
    snap('review','#review')
    click('#backEdit')
    click('#auto')
    snap('auto','#settings')
    click('#auto')
    click('#batch')
    click('#batchYes')
    page.get_by_text('所有课程均收到成功或已选提示',exact=False).wait_for(timeout=30000)
    assert page.evaluate("clicks===2 && done.has('HIS03') && done.has('DES01')")
    snap('success','#queue')
    snap('done','output')
    page.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:s=>window.testScript=s}})")
    click('#copy')
    assert page.evaluate('window.testScript')==JS.read_text('utf-8-sig')
    assert not errors,errors
    page.close()
    print('Tutorial example: exact script copy, preview with no selection and two simulated receipts verified.')

def pdf(browser):
    from manual import render
    render(WORK, FILES/GUIDE, browser)
    shutil.copyfile(FILES/GUIDE,WORK/GUIDE)

def archive():
    run([FILES/EXE,'--check'])
    assert (FILES/GUIDE).read_bytes().startswith(b'%PDF-') and (FILES/GUIDE).stat().st_size>100000
    assert (FILES/SCRIPT).read_bytes()==JS.read_bytes()
    path=OUT/(NAME+'.zip')
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for item in BUNDLE:
            z.write(FILES/item, NAME+'/'+item.as_posix())
    with zipfile.ZipFile(path,'r') as z:
        assert z.testzip() is None and len(z.infolist())==len(BUNDLE)
        for item in BUNDLE:
            assert z.read(NAME+'/'+item.as_posix())==(FILES/item).read_bytes()
    print('Verified',path,path.stat().st_size,sha(path.read_bytes()))

if __name__=='__main__':
    jobs=sys.argv[1:] or ['launcher','screens','manual','zip']
    setup()
    if 'launcher' in jobs: compile_launcher()
    if 'screens' in jobs or 'manual' in jobs:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='msedge',headless=True)
            if 'screens' in jobs:assets(browser)
            if 'manual' in jobs:pdf(browser)
            browser.close()
    if 'zip' in jobs:archive()
