"""Offline regression suite. All HTTP(S) requests are intercepted with mock responses."""
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parent
SCRIPT = (BASE / 'haida.user.js').read_text(encoding='utf-8-sig')
MAIN = "https://jxgl.hainanu.edu.cn/jsxsd/framework/xsMainV.htmlx"
CENTER = "https://jxgl.hainanu.edu.cn/jsxsd/xsxk/newXsxkzx"
FIXTURE = (BASE / 'demo.template.html').read_text(encoding='utf-8-sig')
ERRORS = []
# Synthetic rows and public headings only. No student or batch information.
HEADINGS = "课程编号 课程名称 开课单位 分组名 合班名称 学分 上课教师 上课时间 上课地点 上课校区 已选人数 剩余容量 授课方式 时间冲突 操作".split()
def mock_course():
    def row(group, n, conflict):
        cells = ["SYN101", "<a>示范课</a>", "学院", group, "示范合班", "1", "<a>示范教师</a>",
                 "1-8周 星期二 3-4", "模拟教室", "校区", "20", n, "面授", conflict,
                 '<div><a href="#" onclick="chosen++;return false">选课</a></div>']
        return "<tr>" + "".join("<td>"+value+"</td>" for value in cells) + "</tr>"
    return ("<script>let chosen=0, queries=0</script><div><span onclick='queries++'>查询</span></div>"
            "<table id='dataView_wrapper'><tr><td><table id='dataView' class='display dataTable'><thead><tr>"
            + "".join("<th>"+h+"</th>" for h in HEADINGS)+"</tr></thead><tbody>"
            + row("分组01","0","&nbsp;")+row("分组02","4","与已选课程冲突")+row("分组03","2","&nbsp;")
            + "</tbody></table></td></tr></table>")


def route(r):
    if r.request.url == (BASE/'demo.html').as_uri():
        return r.continue_()
    if r.request.url == MAIN:
        html = '<title>教务主页</title><button id="enter">进入</button><script>function enterCenter(){const f=document.createElement("iframe"); f.src="/jsxsd/xsxk/newXsxkzx";document.body.append(f)}document.querySelector("#enter").onclick=enterCenter;</script>'
    elif r.request.url == CENTER+'?demo=1':
        html='<iframe id="selectTable" src="/jsxsd/mock"></iframe><iframe id="selectBottom" src="/jsxsd/xsxk/selectBottom"></iframe>'
    elif r.request.url.endswith('/xsxk/selectBottom'):
        html='<iframe id="selectTable" src="/jsxsd/xsxkkc/getBxxkxx"></iframe>'
    elif r.request.url.endswith('/xsxkkc/getBxxkxx'):
        html=mock_course()
    elif r.request.url == CENTER:
        html = '<title>选课中心</title><iframe src="/jsxsd/mock"></iframe>'
    elif r.request.url.endswith('/jsxsd/mock'):
        html = FIXTURE.replace("/* SOURCE_JS */", "null")
    else:
        return r.abort()
    r.fulfill(content_type='text/html; charset=utf-8',body=html)

def test(p):
    browser=p.chromium.launch(channel='msedge', headless=True)
    page=browser.new_page(viewport={'width':1366,'height':800})
    page.set_default_timeout(4500)
    page.on('pageerror',lambda e: ERRORS.append(str(e)))
    page.route('**/*',route)
    page.clock.install()
    page.clock.pause_at(page.evaluate("new Date(Date.now()+1500).toISOString()"))
    def advance(ms):page.clock.run_for(ms)
    def el(q):return page.locator(q)
    def press(q):el(q).evaluate("b=>b.click()")
    def info():return el('output').text_content()
    def settext(s):el('textarea').fill(s)
    def fixture():return next(f for f in page.frames if f.url.endswith('/jsxsd/mock'))
    def count():return fixture().evaluate('clicks')
    def check(label,passed):
        assert passed, label
        print('OK',label,flush=True)
    page.goto(MAIN)
    page.add_script_tag(content=SCRIPT)
    check('portal guide',el('summary').count()==1 and el('#pick').count()==0)
    advance(190000)
    press('#enter')
    page.wait_for_function('document.querySelector("iframe")?.contentDocument?.querySelector("iframe")?.contentDocument?.querySelector("#left")',polling=50)
    advance(350)
    check('late nested iframe',el('#pick').count()==1)
    press('#pick')
    check('3 visible classes',el('#items button').count()==3)
    press('#items button:first-child')
    check('pick by row','P01' in el('textarea').input_value() and '余量 0' in info() and count()==0)
    settext('大学物理');press('#preview')
    check('ambiguous class blocked','匹配 2 行' in info())
    settext('大学物理 | 王老师')
    press('#auto');press('#query');press('#run')
    check('full class',count()==0 and fixture().evaluate('queries')==1)
    advance(59999)
    check('query interval',fixture().evaluate('queries')==1 and count()==0)
    advance(1100)
    check('query refresh',fixture().evaluate('queries')==2)
    fixture().evaluate("document.querySelector('#release').click()")
    advance(4200)
    check('single click',count()==1 and 'P01' in fixture().locator('#log').inner_text())
    press('#query');press('#auto')
    settext('P02');press('#run')
    check('reminder only',count()==1 and '手动' in info())
    press('#auto')
    settext('P02\nP01');press('#run')
    check('priority order',count()==2 and 'P02' in fixture().locator('#log').inner_text())
    def future():
        page.locator('[type=datetime-local]').evaluate("""e=>{
          const d=new Date(Date.now()+5500);
          e.value=new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,19);
          e.dispatchEvent(new Event('input',{bubbles:true}));
        }""")
    future();press('#run');advance(3900)
    check('no early click',count()==2)
    advance(1800)
    check('timed click',count()==3)
    future();press('#run');press('#stop');advance(7000)
    check('cancel',count()==3)
    settext('P01');future();press('#run')
    fixture().evaluate("document.querySelector('tbody tr td:nth-child(2)').textContent='其他老师'")
    advance(6500)
    check('class changed',count()==3 and '已变' in info())
    fixture().evaluate("document.querySelector('#left').textContent='0'")
    press('#run')
    page.evaluate("document.querySelector('iframe').style.display='none'")
    advance(350)
    check('leave portal',el('#run').count()==0)
    fixture().evaluate("document.querySelector('#left').textContent='1'")
    page.evaluate("document.querySelector('iframe').style.display=''")
    advance(2400)
    check('return without rearming',el('#run').count()==1 and count()==3 and not el('#auto').is_checked())
    page.goto(CENTER);page.add_script_tag(content=SCRIPT)
    settext('P02');press('#auto')
    fixture().evaluate("document.querySelector('tbody tr:nth-child(2) button').disabled=true")
    press('#run');advance(2200)
    check('disabled',count()==0 and '等待' in info())
    press('#stop')
    fixture().evaluate("document.querySelector('tbody tr:nth-child(2) button').disabled=false")
    press('#run');advance(1200)
    check('direct center',count()==1)
    settext('P02');future();press('#run')
    fixture().evaluate("document.body.insertAdjacentHTML('beforeend','<dialog open>确认信息</dialog>')")
    advance(6100)
    check('modal guard',count()==1 and '弹窗' in info())
    fixture().evaluate("document.querySelector('dialog').remove()")
    future();press('#run')
    fixture().locator('tbody tr:nth-child(2) button').evaluate('b=>b.scrollIntoView()')
    fixture().locator('tbody tr:nth-child(2) button').click(force=True,timeout=1500)
    advance(6200)
    check('manual override',count()==2 and '手动操作' in info())
    page.goto(CENTER+'?demo=1')
    page.add_script_tag(content=SCRIPT)
    frm=next(f for f in page.frames if f.url.endswith('getBxxkxx'))
    def totals():return frm.evaluate('[chosen,queries]')
    press('#pick')
    check('live list excludes upper timetable',el('#items button').count()==3 and '可选 1' in info() and '冲突 1' in info())
    press('#items button:first-child')
    check('group name + merged class','分组01' in el('textarea').input_value() and '示范合班' in el('textarea').input_value() and '已识别查询' in info())
    press('#auto');press('#query');press('#run')
    check('span refresh / zero capacity link blocked',totals()==[0,1])
    press('#stop');settext('');press('#pick');press('#items button:nth-child(2)');press('#run')
    check('conflict blocks available link',totals()==[0,1] and '冲突' in info())
    settext('');press('#pick');press('#items button:nth-child(3)');press('#run');advance(3000)
    check('unique available class once',totals()==[1,1])
    frm.evaluate("document.querySelector('#dataView tbody tr:nth-child(3) td:nth-child(12)').textContent='未知'")
    press('#run')
    check('missing capacity blocked',totals()==[1,1] and '余量不明' in info())
    frm.evaluate("document.querySelector('#dataView th:nth-child(14)').textContent='其它'")
    press('#run')
    check('changed schema blocked',totals()==[1,1] and '课表列' in info())
    page.goto((BASE/'demo.html').as_uri())
    page.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:s=>window.copiedScript=s}})")
    press('#copy')
    check('copied source identical',page.evaluate('window.copiedScript')==SCRIPT)
    press('#pick');press('#items button:first-child');press('#auto');press('#run');press('#release');advance(2500)
    check('offline demo',page.evaluate('clicks')==1 and 'P01' in el('#log').inner_text())
    check('no JS errors',not ERRORS)
    browser.close()

with sync_playwright() as p:
    test(p)


