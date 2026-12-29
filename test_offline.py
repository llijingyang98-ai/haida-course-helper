"""Headless Edge tests with synthetic data. All HTTP(S) traffic is intercepted."""
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE = Path(__file__).resolve().parent
SCRIPT = (BASE/'haida.user.js').read_text('utf-8-sig')
DEMO = (BASE/'demo.html').as_uri()
SCHOOL = 'https://jxgl.hainanu.edu.cn/jsxsd/'
CENTER = SCHOOL+'xsxk/newXsxkzx'
HOME = SCHOOL+'framework/xsMainV.htmlx'
HEAD = '课程编号 课程名称 开课单位 分组名 合班名称 学分 上课教师 上课时间 上课地点 上课校区 已选人数 剩余容量 授课方式 时间冲突 操作'.split()
MOCK = '''<title>教学班模拟</title>
<div><input id="kcxx"><input id="skls"><span id="doSearch">查询</span></div>
<div id="dataView_processing" style="display:none">加载中</div>
<table id="dataView_wrapper"><tr><td><table id="dataView" class="display dataTable"><thead><tr>HEADINGS</tr></thead><tbody></tbody></table></td></tr></table>
<div id="dataView_paginate"><a id="dataView_first">首页</a><a id="dataView_previous">上一页</a><a class="paginate_active">1</a><a id="dataView_next">下一页</a></div>
<div id="receipt" role="alert"></div>
<script>
const all=[
 ['DEMO101','示范课甲','01','甲老师','周二 1-2','0',''],
 ['DEMO101','示范课甲','02','甲老师','周一 5-6','3','与已选课程冲突'],
 ['DEMO101','示范课甲','03','甲老师','周四 1-2','3',''],
 ['DEMO202','示范课乙','01','乙老师','周五 1-2','5',''],
 ['DEMO303','示范课丙','01','丙老师','周五 5-6','3','']
];
const $=s=>document.querySelector(s);
let page=1,delay=80,freeze=false,pause=false,submit='retry',dup=false,reject=false,seq=0;
function render(){
 const data=all.filter(r=>(r[0]+r[1]).includes($('#kcxx').value)&&r[3].includes($('#skls').value));
 let rows=data.slice((page-1)*2,page*2);
 if(dup&&rows.length)rows.push(rows[0]);
 const tbody=$('#dataView tbody');tbody.replaceChildren();
 for(const r of rows){
  const tr=tbody.insertRow();
  const seats=top.fullList?.includes(r[0])?'0':r[5];
  const course=[r[0],r[1],'学院',r[2],'模拟合班'+r[2],'2',r[3],r[4],'模拟地点','校区','20',seats,'面授',r[6]||'&nbsp;'];
  for(const value of course)tr.insertCell().innerHTML=value;
  const div=document.createElement('div');tr.insertCell().append(div);
  const b=document.createElement('a');b.textContent='选课';b.href='#example-stable-course-'+r[0]+r[2];div.append(b);
  b.onclick=e=>{
   e.preventDefault();top.events.push(['select',r[0]+r[2],top.Date.now()]);
   const rtype=top.responseMode||(top.persistRetries&&top.events.filter(e=>e[0]==='select'&&e[1]===r[0]+r[2]).length>1?'success':submit);
   setTimeout(()=>{
    const msg=document.createElement('div');msg.className='layui-layer-msg';
    if(rtype==='unknown')return;
    if(rtype==='native'){alert(seq++===0?'选课失败，课程已满':'选课成功！');return}
    if(rtype==='nativeCaptcha'){alert('选课失败，请输入验证码');return}
    if(rtype==='nativeConfirm'){confirm('确认选课？');return}
    if(rtype==='nativeGeneric'){alert('请确认选课结果');return}
    if(rtype==='marked'){b.textContent='已选';return}
    if(rtype==='retry')msg.textContent=seq++===0?'选课失败，课程已满':'选课成功！';
    else if(rtype==='always')msg.textContent='选课失败';
    else if(rtype==='rate')msg.textContent='操作过于频繁，请稍后重试';
    else if(rtype==='invalid')msg.textContent='课程不符合选课条件，选课失败';
    else if(rtype==='login')msg.textContent='请先登录';
    else if(rtype==='confirm')msg.textContent='是否确认选课？';
    else if(rtype==='same')msg.textContent='您已选过该门课程';
    else if(rtype==='timeout')msg.textContent='选课失败，网络异常';
    else msg.textContent='选课成功';
    document.body.append(msg);setTimeout(()=>msg.remove(),350);
   },100);
  };
 }
 if(!tbody.rows.length)tbody.insertRow().insertCell().textContent='对不起，查询不到任何相关数据';
 $('.paginate_active').textContent=page;
 $('#dataView_next').className=page*2>=data.length?'paginate_button_disabled':'paginate_button';
 $('#dataView_processing').style.display='none';
}
function refresh(what){
 top.events.push([what,$('#kcxx').value,top.Date.now(),$('#skls').value]);
 if(freeze)return;
 if(reject){$('#receipt').textContent='系统繁忙，请稍后重试';setTimeout(()=>$('#receipt').textContent='',600);return}
 $('#dataView_processing').style.display='block';setTimeout(render,delay);
}
$('#doSearch').onclick=()=>{page=1;refresh('query')};
$('#dataView_previous').onclick=()=>{page--;refresh('previous')};
$('#dataView_next').onclick=()=>{page++;refresh('next')};
$('#dataView_first').onclick=()=>{page=1;refresh('first')};
render();
</script>'''.replace('HEADINGS',''.join('<th>'+name+'</th>' for name in HEAD))
def route(r):
    url=r.request.url
    if url == DEMO:return r.continue_()
    if url == HOME:
        html='<title>教务</title><script>window.events=[]</script><button id="enter" onclick="document.querySelector(\'iframe\').src=\'/jsxsd/xsxk/newXsxkzx\'">进入</button><iframe></iframe>'
    elif url == CENTER:
        html='<title>学生选课</title><script>window.events=[]</script><iframe id="selectTable" src="/jsxsd/mock"></iframe><iframe width="850" height="520" id="selectBottom" src="/jsxsd/xsxk/selectBottom"></iframe>'
    elif url.endswith('/xsxk/selectBottom'):
        html='''<li onclick="go('getBxxkxx')">必修选课</li><li onclick="go('getXxxk')">选修选课</li><li onclick="go('getKnjxk')">专业内跨年级选课</li>
        <iframe id="selectTable" width="810" height="410" src="/jsxsd/xsxkkc/getBxxkxx"></iframe>
        <script>function go(name){document.querySelector('iframe').src='/jsxsd/xsxkkc/'+name}</script>'''
    elif url.endswith('/jsxsd/mock'):
        html='<table><tr><td>示范课</td><td>选课</td></tr></table>'
    elif '/jsxsd/xsxkkc/' in url:html=MOCK
    else:return r.abort()
    r.fulfill(content_type='text/html; charset=utf-8',body=html)

def run(p):
    b=p.chromium.launch(channel='msedge',headless=True)
    page=b.new_page(viewport={'width':1366,'height':820})
    page.set_default_timeout(3500)
    errs=[];tests=[]
    page.on('pageerror',lambda e:errs.append(str(e)))
    dialogs=[]
    def dismiss(dialog):
        dialogs.append(dialog.type)
        dialog.dismiss()
    page.on('dialog',dismiss)
    page.route('**/*',route)
    page.clock.install()
    page.clock.pause_at(page.evaluate('new Date(Date.now()+1500).toISOString()'))
    def step(ms):
        while ms>0:
            n=min(100 if ms<12000 else 1500,ms);page.clock.run_for(n);ms-=n
    def lo(q):return page.locator(q)
    def click(q):lo(q).evaluate('b=>b.click()')
    def info():return lo('output').inner_text()
    def cards():return lo('#queue').inner_text()
    def events():return page.evaluate('window.events')
    def selected():return [e[1] for e in events() if e[0]=='select']
    def frame():return next(f for f in page.frames if '/xsxkkc/' in f.url)
    def f(js):return frame().evaluate(js)
    def check(label,exp):
        if not exp:
            print('FAIL',label,info(),cards(),page.evaluate('window.events?.slice(-10)'),errs,flush=True)
            raise AssertionError(label)
        tests.append(label)
    def fresh():
        page.goto(CENTER);page.add_script_tag(content=SCRIPT)
        lo('#seconds').fill('1')
    def add(n):
        f('page='+str((n-1)//2+1)+';render()')
        click('#pick');click('#items button:nth-child('+str((n-1)%2+1)+')')
    def start(mode='retry'):
        f('submit="'+mode+'"')
        click('#auto');click('#run')
    def scenario(mode,ms):
        fresh();add(4);start(mode);step(ms)
    page.goto(HOME);page.add_script_tag(content=SCRIPT)
    check('portal guide',lo('summary').count()==1 and not lo('#pick').count())
    click('#enter')
    page.wait_for_function("document.querySelector('iframe').contentDocument?.querySelector('#selectBottom')!=null")
    step(400)
    check('late portal activation',lo('#pick').count()==1)
    page.evaluate("document.querySelector('iframe').style.display='none'");step(300)
    check('portal cleanup',not lo('#pick').count())
    fresh();click('#pick')
    check('correct table, not timetable',lo('#items button').count()==2 and '冲突 1' in info())
    click('#items button:first-child');click('#pick')
    check('duplicate guard',lo('#items button:first-child').is_disabled())
    click('#pick');add(4);add(5)
    check('queue across three pages',lo('article').count()==3 and '模拟合班' in cards())
    click('#auto');click('#preview');step(3500)
    check('read only preview despite auto',not selected() and '未提交' in info() and len(events())==3)
    check('exact search keys',[(e[1],e[3]) for e in events()]==[('DEMO101','甲老师'),('DEMO202','乙老师'),('DEMO303','丙老师')])
    check('global delay',all(b[2]-a[2]>=1000 for a,b in zip(events(),events()[1:])))
    click('#queue article:nth-child(3) button:first-child')
    check('priority change','示范课丙' in lo('article').nth(1).inner_text())
    click('#queue article:first-child button:last-child')
    check('remove target',lo('article').count()==2)
    click('#clear')
    check('clear and disarm',not lo('article').count() and not lo('#auto').is_checked())
    fresh();add(3);add(4);start();step(13800)
    check('search pagination',events()[1][0]=='next')
    check('failure retries after requery',selected()==['DEMO10103','DEMO20201','DEMO10103'])
    check('all completed','所有课程' in info() and lo('#stop').is_disabled())
    step(5000);check('no duplicate after completion',len(selected())==3)
    fresh();add(1);add(2);start();step(3500)
    check('full and conflict wait',not selected() and '已满' in cards() and '冲突' in cards())
    f("all[0][5]='1'");step(9800)
    check('opens and retries then skips sibling',selected()==['DEMO10101']*2 and '停止备选' in cards() and lo('#stop').is_disabled())
    fresh();add(4);click('#run');step(750)
    check('default alert only',not selected() and '发现余量' in info())
    fresh();add(4);lo('#seconds').fill('0');click('#run')
    check('reject zero interval',not events() and '正整数' in info())
    lo('#seconds').fill('3');start('always');step(10800)
    check('repeat explicit failure',len(selected())==3 and not lo('#stop').is_disabled())
    for action in ['select','query']:
        a=[e for e in events() if e[0]==action]
        check('custom interval '+action,all(y[2]-x[2]>=3000 for x,y in zip(a,a[1:])))
    click('#stop');before=events();step(8000)
    check('stop cancels future actions',before==events())
    for mode,ms in [('rate',5000),('timeout',5000),('login',5000),('invalid',4500),('unknown',62000),('confirm',62000),('same',3500),('marked',4000)]:
        scenario(mode,ms);check(mode+' no duplicate',len(selected())==1 and lo('#stop').is_disabled())
    fresh();add(4);f('freeze=true');start();step(26500)
    check('stale query never submitted',not selected() and '未收到新表格' in info())
    fresh();add(4);f("all[3][5]='未知'");start();step(1600)
    check('unknown capacity',not selected() and '余量不明' in cards())
    fresh();add(4);f('dup=true');start();step(1800)
    check('ambiguous class',not selected() and '相同班级' in info())
    fresh();add(4);f("all[3][4]='变更时间'");start();step(1400)
    check('changed class blocked',not selected() and '未找到' in cards())
    fresh();add(4);f("document.querySelector('#dataView th:nth-child(14)').textContent='备注'");start();step(1300)
    check('column changed',not selected() and '课表列' in info())
    fresh();add(4);f("document.body.insertAdjacentHTML('beforeend','<dialog open>请确认</dialog>')");start();step(2000)
    check('open modal guard',not events() and '弹窗' in info())
    fresh();add(4);f("delay=2200");start();step(1200);click('#stop');step(3100)
    check('cancel during load',len(events())==1 and not selected())
    fresh();add(4);f('reject=true');start();step(5800)
    check('server busy backoff',len(events())==1 and not selected() and '繁忙' in cards())
    fresh();add(4)
    lo('#date').evaluate("""e=>{const d=new Date(Date.now()+5600);e.value=new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,19)}""")
    start('success');step(4100);check('no early actions',not events())
    step(3500);check('timed selection',len(selected())==1)
    fresh();add(1);start();step(780)
    frame().locator('#kcxx').fill('other');step(2500)
    check('manual intervention',len(events())==1 and lo('#stop').is_disabled())
    fresh();add(1)
    bottom=next(fr for fr in page.frames if fr.url.endswith('/xsxk/selectBottom'))
    bottom.evaluate("go('getXxxk')")
    page.wait_for_function("document.querySelector('#selectBottom').contentDocument.querySelector('iframe').contentDocument?.querySelector('#dataView')&&document.querySelector('#selectBottom').contentDocument.querySelector('iframe').contentDocument.location.pathname.endsWith('getXxxk')")
    add(4);click('#preview');step(7600)
    check('switch required and elective',len(events())==2 and '预览完成' in lo('summary').inner_text() and not selected())
    fresh();add(1);lo('#seconds').fill('600');start();step(1100)
    for i in range(4):
        page.clock.fast_forward(600000);step(600)
    check('after 30min still running',len(events())>=4 and not lo('#stop').is_disabled())
    click('#stop')
    fresh();add(4);f("submit='unknown'");click('#auto');click('#run');step(850);click('#stop');click('#run');step(1200)
    check('uncertain result never auto rearmed',len(selected())==1 and '待核对' in cards())
    dialogs.clear();fresh();add(4);f('window.prevAlert=window.alert;true');start('native');step(5600)
    check('native failure retries then succeeds',len(selected())==2 and not dialogs and '所有课程' in info())
    check('scoped alert restored',f('window.prevAlert===window.alert'))
    scenario('nativeCaptcha',3300)
    check('native CAPTCHA not suppressed',dialogs==['alert'] and len(selected())==1 and lo('#stop').is_disabled())
    scenario('nativeConfirm',3800)
    check('native confirmation never auto accepted',dialogs==['alert','confirm'] and len(selected())==1)
    scenario('nativeGeneric',3500)
    check('unrelated alert preserved',dialogs==['alert','confirm','alert'] and len(selected())==1)
    scenario('same',3000)
    check('same course is not a success claim','请核对具体班级' in cards() and '需检查' in lo('summary').inner_text())
    fresh();add(4)
    f('''const elem=document.createElement('input');elem.type='button';elem.value='查询';elem.onclick=document.querySelector('#doSearch').onclick;document.querySelector('#doSearch').replaceWith(elem)''')
    click('#preview');step(1100)
    check('cross-grade input query',len(events())==1 and '搜索结果' in cards())
    def lookup(keyword='',teacher='',enter=False):
        lo('#keyword').fill(keyword);lo('#teacher').fill(teacher)
        if enter:lo('#teacher').press('Enter')
        else:click('#search')
        step(900)
    def results():return lo('#items').inner_text()
    def hint():return lo('#feedback').inner_text()
    fresh();click('#search')
    check('blank input',not events() and '请输入' in hint())
    click('#auto')
    lookup('示范课甲','甲老师',True)
    check('search by name and teacher',len(events())==1 and events()[0][1]=='示范课甲' and events()[0][3]=='甲老师' and 'DEMO101' in results())
    check('search only when auto checked',not selected() and '2 条' in hint())
    click('#items button:first-child')
    check('search adds matching class',lo('article').count()==1 and '模拟合班01' in cards() and lo('#items button:first-child').is_disabled())
    click('#nextPage');step(900)
    check('manual search next','第 2 页' in hint() and '模拟合班03' in results())
    click('#items button:first-child');click('#backPage');step(900)
    check('manual search previous','第 1 页' in hint() and lo('article').count()==2 and lo('#items button:first-child').is_disabled())
    lookup('DEMO202')
    check('number from other page','示范课乙' in results() and events()[-1][3]=='')
    click('#items button:first-child')
    lookup('','丙老师')
    check('teacher only',lo('#items button').count()==1 and '示范课丙' in results() and events()[-1][1]=='')
    click('#items button:first-child')
    check('same and different classes',lo('article').count()==4 and not selected())
    lo('#scope').select_option('getBxxkxx');lookup('示范课甲','不匹配')
    check('empty result keeps targets','未查到课程' in hint() and not lo('#items button').count() and lo('article').count()==4)
    click('#preview');step(10000)
    check('monitor can recover after manual empty search',not selected() and '预览完成' in lo('summary').inner_text() and cards().count('搜索结果第')==4)
    fresh();lookup('示范课');click('#items button:first-child');click('#items button:nth-child(2)')
    check('multi add from same result',lo('article').count()==2 and not selected())
    lo('#keyword').fill('新搜索')
    check('typing clears stale rows',not lo('#items button').count() and lo('article').count()==2)
    f('delay=2700');click('#search');step(220)
    check('search lock',lo('#run').is_disabled() and lo('#search').is_disabled() and lo('#cancelSearch').is_visible())
    click('#cancelSearch');step(3000)
    check('cancel and ignore late result',not lo('#items button').count() and not lo('#search').is_disabled() and '取消搜索' in info())
    fresh();lookup('DEMO101');f('page=2;render()');click('#items button:first-child')
    check('manual table change cannot add stale result',not lo('article').count() and '切换' in hint())
    fresh();lo('#scope').select_option('getXxxk');lo('#keyword').fill('DEMO202');click('#search');step(4100)
    check('search in other category','选修选课' in hint() and '示范课乙' in results())
    click('#items button:first-child');click('#preview');step(1200)
    check('new target preview',not selected() and '预览完成' in lo('summary').inner_text() and '余量 5' in cards())
    fresh();lookup('DEMO202','乙老师');click('#items button:first-child');start('retry');step(5000)
    check('newly searched target retry',selected()==['DEMO20201']*2 and '所有课程' in info())
    def review():
        click('#batch')
    def proceed(mode='success'):
        f('submit="'+mode+'"')
        click('#batchYes')
    def continue_adding():
        click('#more')
    def batch_pair(mode='success'):
        fresh();add(4);add(5);review();proceed(mode)
    fresh();lookup('示范课乙','乙老师');click('#items button:first-child')
    check('action available',lo('#batch').is_visible() and lo('#more').is_visible() and lo('#toQueue').is_visible())
    click('#toQueue')
    check('review shortcut hides results',lo('#browse').is_hidden() and lo('#queue article').count()==1)
    continue_adding()
    check('continue adding clears only fields',lo('#keyword').input_value()==lo('#teacher').input_value()=='' and lo('#keyword').evaluate('e=>e.getRootNode().activeElement===e') and lo('#queue article').count()==1)
    lookup('DEMO303');click('#items button:first-child')
    check('preserved first choice','示范课乙' in lo('article').first.inner_text() and lo('article').count()==2)
    click('#queue article:first-child button:nth-child(2)')
    check('down arrow order','示范课丙' in lo('article').first.inner_text() and lo('#queue article:last-child button:nth-child(2)').is_disabled())
    review();step(1100)
    check('review no submit',not selected() and lo('#review').is_visible() and '2 门课' in lo('#reviewTotal').inner_text() and lo('#queue article button:first-of-type').first.is_disabled())
    click('#backEdit');step(600)
    check('back cancels without side effect',lo('#review').is_hidden() and lo('#batch').is_visible() and not selected() and lo('article').count()==2)
    lo('#seconds').fill('30');review();proceed();click('#batchYes');step(3100)
    check('sequential confirmation first, second',selected()==['DEMO30301','DEMO20201'] and len(events())==6)
    check('advance without waiting for interval',events()[-2][2]-events()[-3][2]<1100)
    check('clean after all confirmed',lo('#running').is_hidden() and lo('#stop').is_disabled() and not lo('#auto').is_checked() and '所有课程' in info())
    checkpoint=events();step(61000)
    check('no background rerun',events()==checkpoint)
    fresh();add(4);click('#auto')
    check('explicit monitor label',lo('#run').inner_text()=='开始自动选课' and lo('#run').get_attribute('data-submit')=='yes')
    f("submit='success'");click('#run');step(2600)
    check('monitor auto click even if no batch',selected()==['DEMO20201'] and not lo('#auto').is_checked() and '所有课程' in info())
    batch_pair('retry');step(900)
    check('batch failure no skip',selected()==['DEMO20201'] and not lo('#running').is_hidden())
    step(5000)
    check('batch retries and continues',selected()==['DEMO20201','DEMO20201','DEMO30301'] and '所有课程' in info())
    check('retry respects interval',events()[2][2]-events()[1][2]>=1000)
    batch_pair('always');step(4500);click('#pause');after=events();step(8000)
    check('stop cancels all retries',len(selected())>=2 and set(selected())=={'DEMO20201'} and events()==after and not lo('#auto').is_checked())
    fresh();add(1);add(4);review();proceed();step(4100)
    check('first course full blocks next',not selected() and set(e[1] for e in events())=={'DEMO101'})
    f("all[0][5]='2'");step(11200)
    check('open seat releases order',selected()==['DEMO10101','DEMO20201'])
    fresh();add(1);add(3);add(4);review()
    check('backups not counted as separate course','2 门课' in lo('#reviewTotal').inner_text() and '3 个待选班级' in lo('#reviewTotal').inner_text())
    proceed();step(7300)
    check('first available alternative confirmed',selected()==['DEMO10103','DEMO20201'] and '停止备选' in cards())
    fresh();add(2);add(4);review();proceed();step(3700)
    check('conflict pauses without submission',not selected() and '时间冲突' in info() and '需检查' in lo('summary').inner_text())
    for mode,ms in [('unknown',63000),('timeout',3500),('same',2300),('rate',2500),('invalid',2500),('login',2600),('confirm',62000)]:
        batch_pair(mode);step(ms)
        check('batch pauses on '+mode,selected()==['DEMO20201'] and lo('#stop').is_disabled() and '需检查' in lo('summary').inner_text())
    batch_pair('unknown');step(760);click('#pause');step(1200)
    check('stop pending flags review',selected()==['DEMO20201'] and '待核对' in cards() and lo('#running').is_hidden())
    review();step(500)
    check('batch cannot restart unresolved',lo('#review').is_hidden() and '待核对' in info() and selected()==['DEMO20201'])
    fresh();add(4);add(5);f("freeze=true");review();proceed();step(26300)
    check('batch stale table safe',not selected() and '未收到新表格' in info())
    fresh();add(4);add(5);f("""const renderOriginal=render;render=function(){renderOriginal();const b=document.querySelector('#dataView tbody a');if(b&&b.closest('tr').innerText.includes('DEMO202')){b.textContent='退课';b.onclick=()=>top.events.push(['drop','unexpected'])}}""");review();proceed();step(3600)
    check('freshly selected target is skipped and never dropped',selected()==['DEMO30301'] and not [e for e in events() if e[0]=='drop'] and '页面显示已选' in cards())
    fresh();add(4);add(5);f("""const renderNormal=render;render=function(){renderNormal();if($('#skls').value)$('#dataView tbody').innerHTML='<tr><td>无数据</td></tr>'}""");review();proceed();step(7200)
    check('teacher fallback keeps exact class',selected()==['DEMO20201','DEMO30301'] and any(e[0]=='query' and not e[3] for e in events()))
    fresh();add(4);f("""const renderOld=render;render=()=>{renderOld();$('#dataView tbody a').href='#different-action-stale-unique'}""");review();proceed();step(1300)
    check('changed action cannot submit',not selected() and '标识已变化' in info())
    fresh();add(4);f("""const renderOld=render;render=()=>{renderOld();$('#dataView tbody a').textContent='退课'}""");review();proceed();step(1800)
    check('drop is a terminal state',not selected() and '页面显示已选' in cards() and lo('#stop').is_disabled())
    fresh();add(4);lo('#seconds').fill('0');review()
    check('bad interval blocks ordered start',lo('#review').is_hidden() and '正整数' in info() and not events())
    fresh();add(4);add(5);review();proceed('native');step(6200)
    check('native receipt transitions',selected()==['DEMO20201','DEMO20201','DEMO30301'] and '所有课程' in info())
    fresh();add(4);add(5);review();proceed('marked');step(3500)
    check('row indicator transitions',selected()==['DEMO20201','DEMO30301'] and '所有课程' in info())
    fresh();add(4);add(5);review();proceed('confirm');step(2500)
    check('ambiguous confirmation cannot advance',selected()==['DEMO20201'] and not lo('#stop').is_disabled())
    click('#pause');step(750)
    fresh();add(4)
    lo('#date').evaluate("""e=>{const d=new Date(Date.now()+5600);e.value=new Date(d.getTime()-d.getTimezoneOffset()*60000).toISOString().slice(0,19)}""")
    review();proceed();step(2100)
    check('batch timer no early action',not events())
    click('#pause');step(5600)
    check('batch cancelled timer no delayed click',not events())
    fresh();add(4);add(5)
    f("""const renderOriginal=render;render=()=>{renderOriginal();for(const b of document.querySelectorAll('#dataView tbody a')){b.onclick=null;b.href='javascript:void(window.testClass())'}};window.testClass=()=>{top.events.push(['select',$('#kcxx').value+'01',top.Date.now()]);alert('选课成功！')};render()""")
    click('#clear');add(4)
    click('#auto');click('#run');step(3500)
    check('school-style JS link runs',selected()==['DEMO20201'] and '所有课程' in info())

    def nav():
        return next(fr for fr in page.frames if fr.url.endswith('/xsxk/selectBottom'))
    def menu(js):return nav().evaluate(js)
    def labels():return lo('#scope option').all_text_contents()
    def add_nav():
        menu("""() => {
          let head=document.createElement('ul');head.className='layui-tab-title';
          document.body.prepend(head);
          let first=true;
          for(const e of [...document.querySelectorAll('li')]){
            head.append(e);if(first){e.classList.add('layui-this');first=false}
          }
          const setup=(el,route)=>{
            el.onclick=()=>{
              for(const other of head.children)other.classList.remove('layui-this');
              el.classList.add('layui-this');top.events.push(['nav',el.textContent,top.Date.now()]);go(route);
            }
          };
          for(const [n,route] of ['getBxxkxx','getXxxk','getKnjxk'].entries())setup(head.children[n],route);
          window.appendEntry=(name,key,flags='')=>{
            const l=document.createElement('li');l.textContent=name;l.className=flags;head.append(l);setup(l,key);return l;
          };
          appendEntry('选课学分情况','score');
          appendEntry('选课结果','results');
          appendEntry('选课/退选日志','log');
          appendEntry('安全退出选课','exit');
          appendEntry('切换选课轮次','turn');
          appendEntry('选课操作说明','help');
          appendEntry('退课','drop');
          appendEntry('选课','action');
          appendEntry('选课须知','terms');
          appendEntry('选课申请','post');
          appendEntry('公共选修课','demoCommon');
          appendEntry('跨专业跨年级选课','demoAcross');
          appendEntry('新生研讨课选课','demoSeminar');
          appendEntry('艺术课','demoArt');
          appendEntry('隐藏选课','hide').hidden=true;
          appendEntry('实训课选课（未开放）','closed','layui-disabled');
        }""")
        step(350)
    def goto_scope(name):
        lo('#scope').select_option(label=name)
        click('#search');step(2400)
    def last_menu():return [x[1] for x in events() if x[0]=='nav']
    def scope_search(word,button):
        lo('#keyword').fill(word);click(button);step(3100)
    fresh()
    check('legacy menu seen','必修选课' in labels() and '专业内跨年级选课' in labels())
    check('initial shortcuts truthful',all(lo(q).get_attribute('data-present')=='no' for q in ['#publicScope','#majorScope']))
    lo('#keyword').fill('DEMO202');click('#publicScope');step(1500)
    check('no fallback to required',not events() and '没有显示' in hint() and '公选课' in hint())
    click('#search');step(500)
    check('unavailable remains selected and safe',not events() and '公选课' in hint())
    click('#majorScope');step(450)
    check('within-major grade is not cross-major',not events() and '没有显示' in hint() and '跨专业选课' in hint())
    add_nav()
    check('dynamic menu appearance',{'公共选修课','跨专业跨年级选课','新生研讨课选课','艺术课'}<=set(labels()) and '隐藏选课' not in labels())
    check('blocked non courses',not any(s in ''.join(labels()) for s in ['退出','退选','结果','日志','说明','学分情况','申请','须知','退课','轮次']))
    check('disabled tabs excluded from click',lo('option[value="tab:实训课选课"]').is_disabled())
    check('aliases live',lo('#publicScope').get_attribute('data-present')=='yes' and lo('#majorScope').get_attribute('data-present')=='yes')
    check('scan has no requests',not events())
    scope_search('DEMO202','#publicScope')
    check('public shortcut filters after switch',last_menu()==['公共选修课'] and '示范课乙' in results() and '公共选修课' in hint() and 'demoCommon' in frame().url and not selected())
    click('#items button:first-child');continue_adding()
    scope_search('DEMO303','#majorScope')
    check('major shortcut independent from grade',last_menu()[-1]=='跨专业跨年级选课' and 'demoAcross' in frame().url and '示范课丙' in results())
    click('#items button:first-child')
    check('records carry exact source tabs','公共选修课' in cards() and '跨专业跨年级选课' in cards() and lo('article').count()==2)
    click('#preview');step(8600)
    check('cross scope preview',last_menu()[-2:]==['公共选修课','跨专业跨年级选课'] and not selected() and '预览完成' in lo('summary').inner_text() and cards().count('搜索结果第')==2)
    menu("document.querySelectorAll('li').forEach(e=>{if(e.textContent==='公共选修课')e.remove()})");step(320)
    before=events();click('#preview');step(900)
    check('removed section cannot redirect queued class',not selected() and before==events() and '没有显示' in info() and '公共选修课' in info())
    fresh();add_nav()
    goto_scope('新生研讨课选课')
    check('arbitrary unknown endpoint works',frame().url.endswith('/demoSeminar') and '已定位' in lo('summary').inner_text() and not selected() and len(events())==1)
    click('#pick');click('#items button:first-child');check('manually read new type','新生研讨课选课' in cards())
    click('#clear');click('#majorScope');step(3000)
    check('no query just open',frame().url.endswith('/demoAcross') and not [e for e in events() if e[0]=='query'])
    click('#scan');check('rescan names and no submit','跨专业跨年级选课' in hint() and not selected())
    fresh();add_nav()
    menu("appendEntry('公选课（网络）','demoNet');true");step(420)
    click('#publicScope');step(2500)
    check('ambiguous public refuses first',not events() and '多个入口' in hint() and '公选课（网络）' in hint())
    goto_scope('公选课（网络）')
    check('explicit alternative reached','demoNet' in frame().url and '已定位' in lo('summary').inner_text())
    fresh();add_nav()
    menu("appendEntry('公共选修课','demoDuplicate');true");step(320)
    click('#publicScope');step(2000)
    check('duplicate label fails closed',not events() and '同名' in hint())
    fresh();add_nav()
    menu("document.querySelectorAll('li').forEach(e=>{if(e.textContent==='公共选修课')e.setAttribute('aria-disabled','true')})")
    step(400);click('#publicScope');step(1700)
    check('closed public respects disabled',not events() and '未开放' in hint())
    menu("document.querySelectorAll('li').forEach(e=>{if(e.textContent==='公共选修课'){e.removeAttribute('aria-disabled');e.textContent='全校性选修课'}})")
    step(450);click('#publicScope');step(3100)
    check('reopened alias detected',frame().url.endswith('/demoCommon') and last_menu()==['全校性选修课'])
    fresh();add_nav()
    menu("document.querySelectorAll('li').forEach(e=>{if(e.textContent==='公共选修课')e.onclick=()=>go('getXxxk')})")
    lo('#keyword').fill('DEMO202');click('#publicScope');step(24700)
    check('different selected tab blocked',not events() and not selected() and '需检查' in lo('summary').inner_text())
    fresh();add_nav()
    menu("document.querySelectorAll('li').forEach(e=>{if(e.textContent==='公共选修课')e.onclick=()=>{}})")
    scope_search('DEMO202','#publicScope');step(22900)
    check('old panel not retagged',not events() and '未确认' in hint())
    fresh();add_nav()
    menu("""() => {document.querySelectorAll('li').forEach(e=>{if(e.textContent==='公共选修课')e.onclick=()=>{for(const x of e.parentElement.children)x.classList.remove('layui-this');e.classList.add('layui-this');document.querySelector('iframe').contentWindow.render()}})}""")
    scope_search('DEMO202','#publicScope')
    check('shared URL freshly redrawn',len(events())==1 and events()[0][0]=='query' and '公共选修课' in hint() and 'DEMO202' in results())
    fresh();add_nav()
    lo('#scope').select_option('@auto');lookup('DEMO303')
    check('auto search stops on first','示范课丙' in results() and not last_menu() and len(events())==1 and lo('#nextScope').is_visible())
    click('#nextScope');step(3100)
    check('auto search continue','选修选课' in hint() and last_menu()==['选修选课'] and not selected())
    click('#items button:first-child');lookup('缺失测试');step(1600);click('#cancelSearch');before=events();step(9500)
    check('cancel prevents subsequent switches',events()==before and not selected() and lo('article').count()==1)
    fresh();add_nav()
    menu("""() => {for(const e of [...document.querySelectorAll('li')]) if(!['必修选课','公共选修课','跨专业跨年级选课'].includes(e.textContent))e.remove()}""")
    f("all.length=0;render()");step(350)
    lo('#scope').select_option('@auto');lookup('DEMO202');step(4700)
    check('auto searches after an empty first section',last_menu()==['公共选修课'] and '示范课乙' in results() and '公共选修课' in hint() and not selected())
    click('#nextScope');step(3100)
    check('auto reaches last section',last_menu()[-1]=='跨专业跨年级选课' and lo('#nextScope').is_hidden() and not selected())
    fresh();add_nav()
    scope_search('DEMO101','#publicScope');click('#nextPage');step(1400)
    check('pagination on discovered section', '第 2 页' in hint() and '模拟合班03' in results())
    menu("go('getXxxk')");step(2300);click('#items button:first-child')
    check('stale result rejected after manual tab switch',not lo('article').count() and not selected())
    fresh();add_nav()
    scope_search('DEMO202','#publicScope');click('#items button:first-child');continue_adding()
    scope_search('DEMO303','#majorScope');click('#items button:first-child')
    review();proceed();step(26800)
    check('batch crosses new sections only on receipt', '所有课程' in info() and selected()==['DEMO20201','DEMO20201','DEMO30301','DEMO30301'])
    fresh();add_nav()
    menu("appendEntry('新课选课','freshDemo');true");step(350)
    lo('#scope').select_option(label='新课选课');menu("document.querySelectorAll('li').forEach(e=>{if(e.textContent==='新课选课')e.remove()})");step(410)
    before=events();lo('#keyword').fill('DEMO202');click('#search');step(3800)
    check('disappeared chosen scope never falls back',before==events() and '没有显示' in hint())
    fresh();add_nav()
    check('auto discovery is initial',lo('#scope').input_value()=='@auto')
    menu("""() => {
      document.body.insertAdjacentHTML('beforeend','<ul class="legend"><li>必修</li><li>限选</li><li>跨专业选课</li></ul>');
      appendEntry('创新创业','demoInnovation');
      appendEntry('校级选修课1','demoPart1');
      appendEntry('校级选修课2','demoPart2');
      appendEntry('通识选修课（已结束）','unavailable');
      appendEntry('选课提交','unsafe');
      appendEntry('体育选课','demoGym').setAttribute('aria-hidden','true');
    }""");step(380)
    check('no legends or buttons',not (set(labels())&{'必修','限选','跨专业选课','选课提交','体育选课'}))
    check('new categories and trailing digits',{'创新创业','校级选修课1','校级选修课2'}<=set(labels()))
    check('ended status disabled',lo('option[value="tab:通识选修课"]').is_disabled())
    goto_scope('创新创业');check('unknown short name navigates safely',frame().url.endswith('/demoInnovation') and not selected())
    fresh();add_nav()
    menu("""() => {
      const nav=document.querySelector('ul.layui-tab-title');
      for(const el of nav.children)if(el.textContent==='跨专业跨年级选课')el.innerHTML='<a href="#">跨专业选课</a>';
    }""");step(380)
    scope_search('DEMO202','#majorScope')
    check('nested anchor only one menu entry',labels().count('跨专业选课')==1 and last_menu()==['跨专业选课'] and 'DEMO202' in results() and not selected())
    fresh();add_nav();click('#publicScope');step(2600)
    scope_search('DEMO202','#search');click('#items button:first-child');continue_adding()
    scope_search('DEMO303','#majorScope');click('#items button:first-child')
    page.evaluate('window.persistRetries=true');click('#auto');click('#run');step(19800)
    check('automatic monitoring revisits each tab',set(selected())=={'DEMO20201','DEMO30301'} and '所有课程' in info() and lo('#stop').is_disabled())

    # Fast-path checks use only synthetic course rows and virtual time.
    def timings(op):return [row[2] for row in events() if row[0]==op]
    def series(op):return [row[1] for row in events() if row[0]==op]
    def prepare_pair(full=False,standard=False):
        fresh();add_nav()
        scope_search('DEMO202','#publicScope');click('#items button:first-child');click('#more')
        scope_search('DEMO303','#majorScope');click('#items button:first-child')
        goto_scope('公共选修课')
        if standard:click('#fast')
        page.evaluate("window.events=[];window.responseMode='success'")
        if full:page.evaluate("window.fullList=['DEMO202','DEMO303']")
    page.goto(CENTER);page.add_script_tag(content=SCRIPT)
    check('fast default is read only',lo('#fast').is_checked() and lo('#seconds').input_value()=='2' and not lo('#auto').is_checked() and not events())
    click('#fast')
    check('standard mode explanation','均按间隔' in lo('#intervalNote').inner_text())
    rounds={}
    for standard in (True,False):
        prepare_pair(True,standard);step(10000);click('#auto');click('#run');step(12300)
        check('pace controls locked '+str(standard),lo('#fast').is_disabled() and lo('#seconds').is_disabled())
        click('#pause');at=timings('query');rounds[standard]=at[2]-at[0]
        check('interleaved query order '+str(standard),series('query')[:4]==['DEMO202','DEMO303']*2 and not selected())
        check('query clock '+str(standard),all(b-a>=1000 for a,b in zip(at,at[1:])))
        check('not running after stop '+str(standard),not lo('#fast').is_disabled() and not lo('#auto').is_checked())
        end=events();step(3000);check('no late switch '+str(standard),events()==end)
    check('switch inside interval halves round',rounds[True]>=4000 and 2000<=rounds[False]<3000)
    for ordered in (True,False):
        prepare_pair();step(10000);lo('#seconds').fill('8')
        if ordered:click('#batch');click('#batchYes')
        else:click('#auto');click('#run')
        step(3900)
        check('chain successful courses '+str(ordered),selected()==['DEMO20201','DEMO30301'] and '所有课程' in info())
        check('only one outstanding click '+str(ordered),timings('query')[1]-timings('select')[0]>=400 and len(timings('query'))==2)
        check('no action on completion '+str(ordered),lo('#stop').is_disabled() and not lo('#auto').is_checked())
    prepare_pair(True);step(10000);lo('#seconds').fill('3');click('#preview');step(4800)
    check('preview overlaps only navigation',len(timings('query'))==2 and 3000<=timings('query')[1]-timings('query')[0]<4000 and '预览完成' in lo('summary').inner_text() and not selected())
    prepare_pair();step(10000);page.evaluate("window.responseMode='always'");lo('#seconds').fill('3');click('#auto');click('#run');step(2400)
    check('rejection holds both clocks',selected()==['DEMO20201'] and not last_menu())
    step(2900);click('#pause')
    check('rejection cooldown before switch',timings('nav')[0]-timings('select')[0]>=3000 and selected()==['DEMO20201','DEMO30301'])
    prepare_pair();f('reject=true');click('#auto');click('#run');step(3500)
    check('server busy holds all tabs',not last_menu() and not selected() and len(events())==1)
    click('#stop')
    prepare_pair(True);step(10000);click('#auto');click('#run');step(750)
    check('next section opens inside interval',len(last_menu())==1 and len(timings('query'))==1)
    click('#pause');checkpoint=events();step(2600)
    check('cancel after preparing next section',events()==checkpoint and not selected())
    prepare_pair();step(10000);page.evaluate("window.responseMode='unknown'");click('#auto');click('#run');step(4500)
    check('pending prevents switch',not last_menu() and selected()==['DEMO20201'])
    click('#pause');step(500);check('unfinished not retried','待核对' in cards() and len(selected())==1)
    prepare_pair();step(10000);page.evaluate("window.responseMode='rate'");click('#auto');click('#run');step(4300)
    check('rate limit halts both lanes',not last_menu() and selected()==['DEMO20201'] and lo('#stop').is_disabled())

    fresh();add(1);add(2);f("all[1][6]=''");click('#batch');f("submit='success'");click('#batchYes');step(1900)
    check('reuse same table only for a backup',series('query')==['DEMO101'] and selected()==['DEMO10102'])
    fresh();add(1);add(2);click('#auto');click('#run');step(2750)
    check('fresh query each new round',len(timings('query'))==3 and not selected())
    f("all[0][5]='2';submit='success'");step(2000)
    check('new vacancy seen on next round',selected()==['DEMO10101'] and '停止备选' in cards())
    fresh();add(1);add(3);click('#batch');f("submit='success'");click('#batchYes');step(2900)
    check('continue to next page for missing backup',series('query')==['DEMO101'] and len(timings('next'))==1 and selected()==['DEMO10103'])
    fresh();add(1);add(2);f("all[1][6]=''");click('#auto');click('#run');step(4100)
    check('failed backup forces new query',selected()==['DEMO10102']*2 and len(timings('query'))==2 and timings('query')[1]-timings('select')[0]>=1000)
    fresh();add(4);add(5);lo('#seconds').fill('3')
    page.evaluate("window.fullList=['DEMO202'];window.responseMode='success'")
    click('#auto');click('#run');step(4700)
    check('success never resets old course delay',series('query')==['DEMO202','DEMO303'] and selected()==['DEMO30301'])
    step(2150);click('#stop')
    check('old course revisited normally',series('query')==['DEMO202','DEMO303','DEMO202'] and timings('query')[2]-timings('query')[1]>=3000)

    # Load protection is independent of elapsed query time and the fast toggle.
    def within_limits(log):
        a=[e[2] for e in log]
        return all(y-x>=500 for x,y in zip(a,a[1:])) and all(
            y-x>=ms for size,ms in ((6,10000),(24,60000)) for x,y in zip(a,a[size:]))
    fresh();add(1);click('#auto');click('#run');step(69900)
    cycle=events()
    check('long poll survives window rollover',len(cycle)>24 and not lo('#stop').is_disabled())
    check('rolling windows on fast path',within_limits(cycle) and not selected())
    click('#stop')
    fresh();add(1)
    for k in range(8):
        click('#preview');step(820)
    check('restarts cannot reset burst limit',len(events())==6 and '限速保护' in info())
    click('#stop');step(12400);check('no action after cancel at limit',len(events())==6)
    fresh();add(4);add(5);lo('#seconds').fill('1');start('always');step(25500)
    check('clicks and queries share limits',within_limits(events()) and len(selected())>=4)
    check('failed submission must be rechecked',all(k[0]=='query' and k[1]==v[1][:7] for k,v in zip(events(),events()[1:]) if v[0]=='select'))
    click('#stop')
    prepare_pair(True);step(10500);click('#run');step(36000)
    check('switches share rolling limit',within_limits(events()) and len(last_menu())>=4 and set(series('query'))=={'DEMO202','DEMO303'})
    click('#stop')
    fresh();add(4);f('reject=true');start('success');step(17000)
    check('busy doubles next wait',len(events())==2 and not selected() and timings('query')[1]-timings('query')[0]>=10000)
    f('reject=false');step(16500)
    check('server recovers conservatively',len(timings('query'))==3 and timings('query')[2]-timings('query')[1]>=20000 and selected()==['DEMO20201'])
    fresh();add(4);f("window.previous=window.alert;const lookupButton=$('#doSearch');lookupButton.onclick=()=>{alert('访问过于频繁');refresh('query')};true")
    start('success');step(2300)
    check('rate alert remains visible and stops',dialogs[-1]=='alert' and '频繁' in info() and not selected() and lo('#stop').is_disabled())
    check('alert handler restored after warning',f('window.previous===window.alert'))
    old=events();click('#run');step(1400)
    check('immediate relaunch blocked after warning',events()==old and lo('#stop').is_disabled())
    step(68000);check('no automatic resume after warning',events()==old and not selected())
    for warning in ('您的账号已被强制下线','登录状态已失效','短时间操作次数过多','请求太快，请稍后再试','HTTP 429 Too Many Requests'):
        fresh();add(1);lo('#seconds').fill('10');start('success');step(910)
        frame().evaluate("""msg=>{const e=document.createElement('div');e.setAttribute('role','alert');e.textContent=msg;document.body.append(e);setTimeout(()=>e.remove(),25)}""",warning)
        step(2600)
        check('short message stops '+warning,len(events())==1 and not selected() and lo('#stop').is_disabled() and '需检查' in lo('summary').inner_text())
    fresh();add(1);lo('#seconds').fill('5');start('success');step(1100)
    f("document.body.innerHTML='<input type=password>'");step(5500)
    check('redirect to login cancels queued operation',len(events())==1 and '登录' in info() and not selected())
    fresh();add(4);start('success');step(350)
    f("$('#kcxx').value='new'");step(1200)
    check('changed field during guard blocks click',not selected() and '条件已改变' in info())
    fresh();add(4);start('success');step(350);click('#stop');step(1200)
    check('stopping in submission gap is clean',not selected() and '待核对' not in cards() and lo('#stop').is_disabled())
    fresh();add_nav();add(1);click('#majorScope');step(3100)
    page.evaluate('window.events=[]');click('#preview');step(3300)
    check('newly opened page can rule out a full exact row',last_menu()==['必修选课'] and not timings('query') and '已满' in cards() and not selected())
    fresh();add_nav();f("all[1][6]='';render()");add(2);click('#majorScope');step(3100)
    page.evaluate('window.events=[]');click('#preview');step(3500)
    check('unmatched or changed row still searched',timings('query') and not selected() and '预览完成' in lo('summary').inner_text())

    page.goto(DEMO)
    page.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:s=>window.copiedScript=s}})")
    click('#copy');check('copy source identical',page.evaluate('window.copiedScript')==SCRIPT)
    lookup('大学物理','王老师');click('#items button:first-child');lookup('ENG02');click('#items button:first-child')
    lo('#seconds').fill('1');click('#auto');click('#run');step(550);click('#release');step(17200)
    check('offline demo retry and success',page.evaluate('clicks===3&&done.size===2'))
    check('no uncaught errors',not errs)
    print('PASS',len(tests),'offline checks')
    b.close()
if __name__=='__main__':
    with sync_playwright() as p:run(p)
