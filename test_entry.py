"""Edge scenarios for the opening page. Every request is answered in memory."""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import json,os
from playwright.sync_api import sync_playwright
from test_offline import SCRIPT, SCHOOL, CENTER, MOCK

ENTRY = SCHOOL+'framework/xsrkxz.htmlx'
ROUNDS = SCHOOL+'xsxk/xklc_list?stage=simulate'
STUDENT = CENTER+'?jx0502zbid=sample-round'
T0 = datetime(2031, 4, 3, 11, 59, 50, tzinfo=timezone(timedelta(hours=8)))
NAME = '第一轮：培养方案内选课（第三批次）'
WHEN = '2031-04-03 12:00~2031-04-05 17:00'
EARLY = '2031-04-03 09:00 ~ 2031-04-05 17:00'
ENTRY_HTML = '''<!doctype html><meta charset="utf-8"><title>入口选择</title>
<style>body{font-family: "Microsoft YaHei";margin:0;background:#f4f8fc}table{width:490px;margin:17vh auto;text-align:center}td{padding:12px}a{display:block;background:#1461aa;color:white;text-decoration:none;padding:16px;border-radius:6px}</style>
<table id="dataList"><tr><td><a href="ROUNDS">进入选课</a></td></tr>
<tr><td><a href="#logout" onclick="throw Error('never logout')">退出登录</a></td></tr>
<tr><td>注意：本页面为选课期间的临时启动页面</td></tr></table>'''.replace('ROUNDS',ROUNDS)

class Session:
    def __init__(self,b,**flags):
        self.args=flags; self.log=[];self.checks=[];self.errors=[]
        self.context=b.new_context(device_scale_factor=flags.get('scale',1),viewport={'width':1390,'height':880},locale='zh-CN',timezone_id='America/New_York',service_workers='block')
        self.context.route('**/*',self.route)
        lag = ""
        if flags.get('empty_frame'):
            lag = """document.addEventListener('DOMContentLoaded',()=>{
              if(window!==top||!document.querySelector('#selectNum'))return;
              const holder=document.createElement('iframe');holder.id='lateDoc';document.body.append(holder);
              if(holder.contentDocument.documentElement)holder.contentDocument.documentElement.remove();
              window.sawEmpty=!holder.contentDocument.documentElement&&!holder.contentDocument.body;
              setTimeout(()=>holder.src='/jsxsd/xsxk/selectTable',750);
            },{once:true});"""
        self.context.add_init_script(lag+"document.addEventListener('DOMContentLoaded',()=>{\n"+SCRIPT+"\n},{once:true})")
        self.page=self.context.new_page(); p=self.page
        p.on('pageerror',lambda err:self.errors.append(str(err)))
        p.on('dialog',lambda dialog:(self.errors.append(dialog.type),dialog.dismiss()))
        p.set_default_timeout(4200)
        p.clock.install(time=T0-timedelta(seconds=3))
        p.clock.pause_at(T0)
        self.lab='unknown'
    def route(self,r):
        u=r.request.url
        self.log.append((r.request.method,u,r.request.resource_type))
        cfg=self.args
        if u==ENTRY:
            page=ENTRY_HTML
            if cfg.get('stale'):page=page.replace('进入选课','入口关闭')
            if cfg.get('badlink'):page=page.replace(ROUNDS,'https://example.invalid/')
        elif u==ROUNDS:
            n=sum(row[1]==ROUNDS for row in self.log)
            def row(text,dt):
                target='''<span style="cursor:pointer" onclick="location.href='STUDENT'">进入选课</span>'''.replace('STUDENT',STUDENT)
                if cfg.get('open_after',0)>n:target='<span>进入选课</span>'
                if cfg.get('off'):target='<span class="disabled" style="cursor:pointer" onclick="throw Error()">进入选课</span>'
                if cfg.get('double'):target+=target
                return '<tr><td>2030-2031-2</td><td>'+text+'</td><td>'+dt+'</td><td>'+target+'</td></tr>'
            rows=row(NAME,cfg.get('when',WHEN))
            if cfg.get('two'):rows+=row('第二轮模拟选课',cfg.get('when',WHEN))
            if cfg.get('changed') and n>1:rows=rows.replace('17:00','17:30')
            if cfg.get('empty'):rows='<tr><td colspan="4">本轮未公布</td></tr>'
            page='<title>选课轮次</title><table><tr><td>学年学期</td><td>选课名称</td><td>选课时间</td><td>操作</td></tr>'+rows+'</table>'
            if cfg.get('warning'):page+='<div role="alert">请勿频繁访问</div>'
            if cfg.get('login'):page='<title>教务</title>请先登录<input type=password>'
        elif u==STUDENT:
            page='''<title>学生选课</title><script>window.events=[];window.responseMode=REPLY</script>
            <iframe id=selectTable src="/jsxsd/xsxk/selectTable"></iframe>
            <iframe id=selectNum width="800" src="/jsxsd/xsxk/selectNum"></iframe>
            <iframe id=selectBottom width="930" height="510" src="/jsxsd/xsxk/selectBottom"></iframe>'''.replace('REPLY',json.dumps(cfg.get('answer','success')))
            if cfg.get('captcha'):page+='<input placeholder="验证码">'
        elif u==SCHOOL+'xsxk/selectNum':
            title='其他批次' if cfg.get('wrong') else NAME
            page=('<div>选课轮次 切换选课轮次</div><div>选课名称：'+title+'</div><div>选课时间：'+cfg.get('when',WHEN)+'</div>'+
                '<div>每天开始时间段：不控制</div><div>选课阶段：</div><i onclick="throw Error()">刷新</i>')
            if cfg.get('no_round'):page='暂未显示'
        elif u==SCHOOL+'xsxk/selectTable':
            page='<ul><li onclick="throw Error()">公选课选课(控制)</li><li onclick="throw Error()">跨专业选课(控制)</li></ul>'
        elif u==SCHOOL+'xsxk/selectBottom':
            page='''<ul class="layui-tab-title"><li class="layui-this">选课学分情况</li>
            <li onclick="go(this,'getBxxkxx')">必修选课</li><li onclick="go(this,'publicCourse')">公选课选课</li>
            <li onclick="go(this,'majorCourse')">跨专业选课</li></ul>
            <span onclick="throw Error()">选课结果</span><span onclick="throw Error()">安全退出选课</span>
            <iframe width="890" height="370" id="course" src="/jsxsd/xsxk/xsxk_tzsm"></iframe>
            <script>function go(el,name){for(const li of document.querySelectorAll('li'))li.className='';
            el.className='layui-this'; top.events.push(['switch',name,top.Date.now()]);
            document.querySelector('iframe').src='/jsxsd/xsxkkc/'+name}</script>'''
            if cfg.get('menu_only') or (cfg.get('second') and sum(row[1]==STUDENT for row in self.log)==1):
                page='<ul class="layui-tab-title"><li class="layui-this">选课学分情况</li></ul>'
        elif u.endswith('/xsxk/xsxk_tzsm'):page='<p>本学期选课情况</p>'
        elif u.startswith(SCHOOL+'xsxkkc/'):
            keep={'getBxxkxx':'DEMO101','publicCourse':'DEMO202','majorCourse':'DEMO303'}[u.split('/')[-1]]
            page=MOCK.replace('const data=all.filter(r=>','const data=all.filter(r=>r[0]==="'+keep+'"&&')
            if cfg.get('same') and keep=='DEMO303':page=page.replace('r[0]==="DEMO303"','r[0]==="DEMO202"')
            if cfg.get('suffix'):page=page.replace('示范课乙','示范课乙（高级）')
            if cfg.get('conflict'):page=page.replace("周五 1-2','5',''", "周五 1-2','5','时间冲突'")
        else:
            self.errors.append('unexpected URL '+u);return r.abort()
        r.fulfill(body=page,content_type='text/html; charset=utf-8')
    def go(self,url=ENTRY):
        self.page.goto(url)
        self.el('summary').first.wait_for(state='visible')
    def el(self,q):return self.page.locator(q)
    def click(self,q):self.el(q).evaluate('el=>el.click()')
    def check(self,what,condition):
        if not condition:
            print('FAIL',self.lab,what,self.page.url,self.log[-6:],self.errors[:2])
            for css in ('#report','output','#queue','#remaining','#subjects','#events','summary'):
                print(css,self.el(css).all_inner_texts()[:1])
            print('anonymized example events',self.events())
            raise AssertionError(what)
        self.checks.append(what)
    def advance(self,ms):
        while ms>0:
            n=min(ms,250)
            self.page.clock.run_for(n)
            ms-=n
    def events(self):
        return self.page.evaluate('window.events||[]')
    def choices(self):return [e[1] for e in self.events() if e[0]=='select']
    def subject(self,word='DEMO202',area='@public',teacher='',group='',add=True):
        self.el('#planWord').fill(word)
        self.el('#area').select_option(area)
        self.el('#planTeacher').fill(teacher);self.el('#planGroup').fill(group)
        if add:self.click('#addPlan')
    def read(self):
        self.click('#loadRounds')
        self.page.wait_for_function("!document.querySelector('body>div:last-child').shadowRoot.querySelector('#loadRounds').disabled")
    def arm(self,mode='preview',seconds='2'):
        self.el('#period').fill(seconds);self.el('#mode').select_option(mode);self.click('#arm')
        self.check('review required',self.el('#commit').is_visible() and not self.el('#cancel').is_visible())
        self.click('#commit')
        self.page.wait_for_function("document.querySelector('body>div:last-child')?.shadowRoot?.querySelector('#remaining')?.textContent!=='准备中'")
    def count(self,url):return sum(u==url for _,u,_ in self.log)
    def stopinfo(self):
        return ''.join(self.el('output').all_inner_texts()+self.el('#report').all_inner_texts())
    def shot(self,key):
        if os.environ.get('KIT_TEMP'):
            self.el('details').screenshot(path=Path(os.environ['KIT_TEMP'])/(key+'.png'),animations='disabled')
    def finish(self):
        self.check('read-only simulated pages only',all(m=='GET' and u.startswith(SCHOOL) for m,u,_ in self.log))
        self.check('no browser errors',not self.errors)
        self.context.close()

def suite(b):
    tests=[]
    def fresh(label,url=ENTRY,**args):
        c=Session(b,**args);c.lab=label;c.go(url)
        tests.append(c)
        print('Scenario',label,flush=True)
        return c
    a=fresh('entry-list-center')
    a.check('show planner on entrance',a.el('#planWord').is_visible() and not a.el('#search').count())
    a.check('does not prefetch or submit',len(a.log)==1 and a.el('#mode').input_value()=='preview')
    a.read()
    a.check('read once via visible link',a.count(ROUNDS)==1 and a.page.url==ENTRY)
    a.check('time set Beijing from page even when system timezone differs',a.el('#when').input_value().startswith('2031-04-03T12:00'))
    a.subject(teacher='乙老师',group='分组01');a.subject('示范课丙','@major')
    a.el('#mode').select_option('ordered')
    a.shot('entry')
    a.arm('ordered')
    a.shot('timer')
    a.advance(9400)
    a.check('before opening no traffic',a.count(ROUNDS)==1 and a.page.url==ENTRY)
    a.advance(700)
    a.page.wait_for_url(ROUNDS)
    a.advance(750)
    a.page.wait_for_url(STUDENT)
    a.advance(14600)
    a.check('two exact cross-section submissions in priority order',a.choices()==['DEMO20201','DEMO30301'])
    a.check('did not enter early',all(x[2]>=int((T0+timedelta(seconds=10)).timestamp()*1000) for x in a.events()))
    a.check('single entry and one-time handoff',a.count(ROUNDS)==2 and a.count(STUDENT)==1 and a.page.evaluate("!sessionStorage.getItem('haida.25.transfer')&&!localStorage.getItem('haida.25.active')"))
    a.check('success and auto disabled','所有课程' in a.stopinfo() and not a.el('#auto').is_checked())
    a.page.reload();a.advance(6500)
    a.check('no replay on reload',not a.choices() and not a.events())
    a.finish()
    a=fresh('edit-draft-cancel',ROUNDS)
    a.check('round read without auto fetch',len(a.log)==1 and NAME in a.el('#round').inner_text())
    a.subject();a.subject();a.check('duplicate prevented',a.el('#subjects .item').count()==1)
    a.subject('示范课丙','@major',group='分组01');a.click('#subjects .item:last-child button:first-child')
    a.check('reorder',a.el('#subjects strong').first.inner_text().endswith('示范课丙'))
    a.click('#subjects .item:first-child button:nth-child(3)')
    a.el('#planTeacher').fill('丙老师');a.click('#addPlan')
    a.check('edit group','丙老师' in a.el('#subjects').inner_text())
    a.page.reload();a.check('draft survives reload',a.el('#subjects .item').count()==2 and '丙老师' in a.el('#subjects').inner_text())
    a.el('#mode').select_option('watch');a.click('#arm');a.click('#rework')
    a.check('review can go back without starting',a.el('#arm').is_visible() and a.count(STUDENT)==0)
    a.arm('watch');a.advance(2500);a.click('#cancel');a.advance(14500)
    a.check('cancel before opening',a.count(STUDENT)==0 and a.el('#mode').input_value()=='preview' and '取消' in a.stopinfo())
    a.click('#resetList');a.page.reload();a.check('empty draft after clear',not a.el('#subjects .item').count());a.finish()
    a=fresh('no-published-batch-yet')
    a.subject('示范课乙','@public',add=False)
    a.click('#arm');a.check('require manual time on blank entry','手动填写' in a.stopinfo())
    a.el('#when').fill('2031-04-03T12:00:02')
    a.arm('preview');a.advance(11800)
    a.check('manual time and zero reads',len(a.log)==1 and a.page.url==ENTRY)
    a.advance(400);a.page.wait_for_url(ROUNDS);a.advance(700);a.page.wait_for_url(STUDENT);a.advance(4900)
    a.check('preview imports unadded last item',not a.choices() and '只查一轮已结束' in a.stopinfo() and '示范课乙' in a.el('#queue').inner_text())
    a.finish()
    a=fresh('multipage',ROUNDS)
    a.subject('DEMO101','getBxxkxx','甲老师','分组03');a.arm('watch')
    a.advance(10400);a.page.wait_for_url(STUDENT);a.advance(8800)
    a.check('unambiguous on page two',a.choices()==['DEMO10103'] and any(e[0]=='next' for e in a.events()))
    a.finish()
    a=fresh('no random first match',ROUNDS)
    a.subject('DEMO101','getBxxkxx','甲老师');a.arm('watch')
    a.advance(10300);a.page.wait_for_url(STUDENT);a.advance(5500)
    a.check('multiple groups rejected',not a.choices() and '多个班级' in a.stopinfo())
    a.finish()
    a=fresh('automatic scan',ROUNDS)
    a.subject('示范课乙','@auto');a.arm('watch','1')
    a.advance(10300);a.page.wait_for_url(STUDENT);a.advance(23300)
    a.check('search all sections and return to unique match',a.choices()==['DEMO20201'] and len(set(x[1] for x in a.events() if x[0]=='switch'))==3)
    a.finish()
    a=fresh('duplicates across sections',ROUNDS,same=True)
    a.subject('DEMO202','@auto');a.arm('watch','1')
    a.advance(10300);a.page.wait_for_url(STUDENT);a.advance(17000)
    a.check('different sections with same course rejected',not a.choices() and '多个班级' in a.stopinfo())
    a.finish()
    a=fresh('disabled to open',ROUNDS,open_after=2)
    a.subject();a.arm('watch');a.advance(10400)
    a.page.wait_for_load_state();a.advance(3400)
    a.page.wait_for_url(STUDENT);a.advance(4500)
    a.check('bounded refresh allowed a late button',a.count(ROUNDS)==2 and a.choices()==['DEMO20201'])
    a.finish()
    a=fresh('never enabled',ROUNDS,off=True)
    a.subject();a.arm('watch')
    for k in [10400,2200,6300,12800,4200]:
        a.advance(k);a.page.wait_for_load_state()
    a.check('static disabled span never clicked',a.count(ROUNDS)<=4 and a.count(STUDENT)==0 and '停止刷新' in a.stopinfo())
    a.finish()
    a=fresh('conflicting rounds',ROUNDS,two=True)
    a.subject();a.click('#arm')
    a.check('two rounds need explicit choice','指定一个轮次' in a.stopinfo() and a.el('#commit').is_hidden())
    a.el('#round').select_option(index=1);a.arm('watch')
    a.advance(10700);a.page.wait_for_url(STUDENT);a.advance(4900)
    a.check('correct named round',a.choices()==['DEMO20201']);a.finish()
    a=fresh('changed schedule',changed=True)
    a.read();a.subject();a.arm('ordered');a.advance(10200)
    a.page.wait_for_url(ROUNDS);a.advance(2300)
    a.check('changed schedule does not proceed','变更' in a.stopinfo() and not a.count(STUDENT));a.finish()
    a=fresh('duplicate buttons',ROUNDS,double=True)
    a.subject();a.arm('watch');a.advance(11500)
    a.check('never pick ambiguous action','多个' in a.stopinfo() and not a.count(STUDENT));a.finish()
    a=fresh('wrong round after entrance',ROUNDS,wrong=True)
    a.subject();a.arm('watch');a.advance(10300);a.page.wait_for_url(STUDENT);a.advance(4200)
    a.check('school round must match','不一致' in a.stopinfo() and not a.events());a.finish()
    a=fresh('missing round label',ROUNDS,no_round=True)
    a.subject();a.arm('watch');a.advance(10300);a.page.wait_for_url(STUDENT);a.advance(25000)
    a.check('missing name stops run','未读到学校' in a.stopinfo() and not a.events());a.finish()
    a=fresh('gate post-login warning',ROUNDS,warning=True)
    a.subject();a.click('#arm');a.advance(11100)
    a.check('frequency alert prevents scheduling',a.el('#commit').is_hidden() and a.count(STUDENT)==0 and '访问受限' in a.stopinfo());a.finish()
    a=fresh('captcha after navigation',ROUNDS,captcha=True)
    a.subject();a.arm('ordered');a.advance(10300);a.page.wait_for_url(STUDENT);a.advance(2600)
    a.check('verification never bypassed',not a.events() and '验证' in a.stopinfo());a.finish()
    a=fresh('stale portal',login=True)
    a.read();a.check('expired session stops read','登录' in a.stopinfo() and not a.count(STUDENT));a.finish()
    a=fresh('external link',badlink=True)
    a.read();a.check('no outbound URL accepted','链接' in a.stopinfo() and len(a.log)==1);a.finish()
    a=fresh('preparation from student screen',STUDENT)
    a.click('#gateReopen');a.check('center shortcut opens planner',a.el('#planWord').is_visible() and a.el('#lookup').is_hidden())
    a.subject('示范课丙','@major','丙老师');a.click('#backCenter');a.click('#gateReopen')
    a.check('draft restored in same page',a.el('#subjects .item').count()==1)
    a.arm('watch');a.advance(15900)
    a.check('start in already open center',a.choices()==['DEMO30301'] and a.count(STUDENT)==1);a.finish()
    a=fresh('credit only then open',ROUNDS,second=True)
    a.subject();a.arm('watch');a.advance(10400);a.page.wait_for_url(STUDENT);a.advance(8600)
    a.page.wait_for_load_state();a.advance(6200)
    a.check('one credit page refresh preserves queue',a.count(STUDENT)==2 and a.choices()==['DEMO20201'])
    a.finish()
    a=fresh('no active menu',ROUNDS,menu_only=True)
    a.subject();a.arm('ordered');a.advance(10400);a.page.wait_for_url(STUDENT);a.advance(8800)
    a.page.wait_for_load_state();a.advance(25100)
    a.check('credit legend is not a control',not a.events() and a.count(STUDENT)==2 and '未显示可用' in a.stopinfo())
    a.finish()

    a=fresh('review and reopen after ambiguity',ROUNDS)
    a.subject('示范课甲','getBxxkxx');a.arm('watch');a.advance(10500)
    a.page.wait_for_url(STUDENT);a.advance(4200)
    a.check('edit unresolved plan available',a.el('#gateReopen').inner_text()=='修改预约清单' and not a.choices())
    a.click('#gateReopen');a.click('#subjects button:nth-child(3)');a.el('#planGroup').fill('03');a.click('#addPlan')
    a.el('#when').fill('2031-04-03T12:00:08');a.arm('watch');a.advance(12000)
    a.check('edited group safely submitted once',a.choices()==['DEMO10103']);a.finish()
    a=fresh('watch mixed subjects after one retry',ROUNDS,answer='retry')
    a.subject('DEMO202','@public','乙老师');a.arm('watch')
    a.advance(10400);a.page.wait_for_url(STUDENT);a.advance(16300)
    a.check('retry uses newly queried row',a.choices()==['DEMO20201','DEMO20201'] and sum(x[0]=='query' for x in a.events())==2)
    a.check('retry timing',a.events()[-1][2]-a.events()[-3][2]>=2000)
    a.finish()
    for title,kwargs,expected in [
        ('only partial match',dict(suffix=True),'未找到'),
        ('conflict prevents ordered submission',dict(conflict=True),'时间冲突'),
        ('blocked by rate warning',dict(answer='rate'),'操作频繁'),
        ('ambiguous response',dict(answer='timeout'),'结果')]:
        a=fresh(title,ROUNDS,**kwargs)
        a.subject('示范课乙' if kwargs.get('suffix') else 'DEMO202','@public')
        a.arm('ordered');a.advance(10300);a.page.wait_for_url(STUDENT);a.advance(13700)
        a.check('unambiguous success required',len(a.choices())==int('answer' in kwargs) and expected in a.stopinfo())
        a.finish()
    a=fresh('same-code alternative',ROUNDS)
    a.subject('DEMO101','getBxxkxx','甲老师','01');a.subject('DEMO101','getBxxkxx','甲老师','03')
    a.arm('ordered','1');a.advance(10500);a.page.wait_for_url(STUDENT);a.advance(23800)
    a.check('alternative picked only once on same code',a.choices()==['DEMO10103'] and '所有课程' in a.stopinfo())
    a.finish()
    a=fresh('page reload cancels timer',ROUNDS)
    a.subject();a.arm('watch');a.advance(3000);a.page.reload();a.advance(18200)
    a.check('no timer restore',a.count(STUDENT)==0 and a.el('#cancel').is_hidden() and a.el('#subjects .item').count()==1)
    a.finish()
    a=fresh('late resume',ROUNDS)
    a.subject();a.arm('watch')
    a.page.clock.fast_forward(350000)
    a.check('stale intent is discarded','已过' in a.stopinfo() and not a.count(STUDENT))
    a.finish()
    a=fresh('manual start and round bounds',ROUNDS)
    a.subject()
    a.el('#when').fill('2031-04-05T17:00');a.click('#arm')
    a.check('end is exclusive','超过' in a.stopinfo() and not a.count(STUDENT))
    a.el('#when').fill('2031-04-03T11:59:53');a.arm('preview')
    a.advance(9200);a.check('earlier manual time waits',a.count(STUDENT)==0)
    a.advance(1300);a.page.wait_for_url(STUDENT);a.advance(4100)
    a.check('no selection in manual preview',not a.choices() and len(a.events())==2)
    a.finish()
    a=fresh('selected schedule already open',ROUNDS,when=EARLY)
    a.subject()
    a.check('already open uses immediate option',a.el('#when').input_value()=='')
    a.el('#mode').select_option('watch');a.click('#arm')
    a.check('explains real click','自动点击' in a.el('#policy').inner_text())
    a.click('#commit');a.page.wait_for_url(STUDENT);a.advance(4500)
    a.check('immediate start in live interval',a.choices()==['DEMO20201']);a.finish()
    a=fresh('no round announcement',empty=True)
    a.read();a.subject();a.el('#when').fill('2031-04-03T12:00:02');a.arm('watch')
    a.advance(13000);a.page.wait_for_url(ROUNDS);a.advance(1040);a.click('#cancel');a.advance(16400)
    a.check('cancel before new round request',a.count(ROUNDS)<=3 and a.count(STUDENT)==0 and '取消' in a.stopinfo());a.finish()
    a=fresh('narrow viewport and keyboard')
    a.page.set_viewport_size({'width':360,'height':620})
    a.el('#planWord').fill('示范课甲');a.el('#planWord').press('Enter')
    a.check('Enter adds course only',a.el('#subjects .item').count()==1 and len(a.log)==1)
    a.check('no horizontal overflow',a.el('main').evaluate('e=>e.scrollWidth<=e.clientWidth'))
    a.finish()
    a=fresh('two tabs',ROUNDS)
    a.subject();a.arm('watch')
    other=a.context.new_page();other.goto(ROUNDS)
    other.locator('#planWord').fill('DEMO202')
    for k in ('#arm','#commit'):other.locator(k).evaluate('e=>e.click()')
    other.get_by_text('另一个选课标签',exact=False).first.wait_for(state='visible',timeout=3500)
    a.check('second tab cannot run',a.count(STUDENT)==0 and a.el('#cancel').is_visible())
    other.close();a.click('#cancel');a.advance(20000)
    a.check('no submissions after cancel',a.count(STUDENT)==0)
    a.finish()

    a=fresh('empty frame at document idle',ROUNDS,empty_frame=True)
    a.subject('DEMO202','@public');a.arm('preview');a.advance(10200);a.page.wait_for_url(STUDENT);a.advance(5500)
    a.check('deliberately observed frame without html or body',a.page.evaluate('window.sawEmpty===true'))
    a.check('student page preview proceeds with late frame',not a.choices() and '只查一轮已结束' in a.stopinfo() and len(a.events())>=2)
    a.check('preview stops after late frame',a.el('#stop').is_disabled() and a.el('#pause').is_hidden());a.finish()
    a=fresh('empty frame and watch',ROUNDS,empty_frame=True)
    a.subject('DEMO202','@public');a.arm('watch');a.advance(10400);a.page.wait_for_url(STUDENT);a.advance(4900)
    a.check('late child frame does not break confirmed auto flow',a.choices()==['DEMO20201'])
    a.check('confirmed result and no residual monitor',a.el('#stop').is_disabled() and '所有课程' in a.stopinfo());a.finish()

    print('PASS',sum(len(c.checks) for c in tests),'entry checks,',len(tests),'scenarios',flush=True)

if __name__=='__main__':
    with sync_playwright() as pw:
        b=pw.chromium.launch(channel='msedge',headless=True)
        try:suite(b)
        finally:b.close()
