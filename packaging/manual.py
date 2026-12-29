"""Compose the illustrated PDF using screenshots from the packaged, disconnected demo."""
from pathlib import Path
import base64
import fitz

def quick_start(version):
    """Return the short plain-text guide for the portable package."""
    return r"""海大选课助手  @VERSION@  /  Windows 使用说明
────────────────────────────────────
这是个人辅助工具。请遵守学校选课规定，最终结果以教务系统为准。
请先将 ZIP 完整解压到一个文件夹，再启动，全程无需管理员权限。

登录后直接看到「入口选择」时
  1. 在右侧「提前填课」里点「读取轮次时间」。这个按钮只读取一次学校轮次列表。
     如果已到「选课轮次」，助手直接识别表格。多个轮次时，请指定目标轮次。
  2. 核对北京时间，可手填到秒。未公布轮次也能先填时间，到点只进入唯一开放轮次。
     轮次已开放时，留空表示确认后立即进入。手填时间早于本轮开选时间会等到开选。
  3. 选栏目，填编号或完整课程名，必要时加教师、分组或教学班号，再点「加入预约」。
     可继续加课、排序、编辑。指定栏目更快，自动找课会核对多个栏目的结果。
  4. 默认「只查一轮」不会提交。要实际选课，选「自动选课（轮流监控）」或「按顺序自动选课」，
     再点「核对预约」和「确认自动选课」。看到倒计时才表示启动。需取消时点「取消预约」。
  5. 保持本页开启、登录有效、电脑唤醒，核对电脑时间。不要刷新、切轮次或另开多个任务。
     等待中没有保活请求。刷新会停掉倒计时，预约清单只在此标签页暂存。关页前请记下目标。
     到点后按学校入口进入，校方验证码和确认弹窗需手动处理。以学校「选课结果」为准。
     有多个匹配时不会自行选班。可点「修改预约清单」补充信息后重新确认。
     如暂时只显示学分情况，助手会等待栏目，必要时更新一次学生选课页面，无栏目则停止。

已经进入学生选课中心
  1. 双击「一键运行.bat」，用 Edge 打开海大教务页。
  2. 若显示常规首页，进入「培养管理 → 选课管理 → 学生选课中心」。
     选择已开放批次，可直接用右侧搜索。空队列时也可点「提前填课 · 预约开选」。
  3. 搜课程名或编号，可再填写教师。点搜索结果里的「＋ 加入监控」。
     点「＋ 继续加课」添加下一门。用 ↑ ↓ 排序，先点「只查一轮」核对。
  4. 选择下方一种方式。完成后打开学校「选课结果」核对班级、教师和时间。
  5. 刷新会清空选课中心的运行队列。已有目标时，先记下班级，别重复打开选课页。

选择合适的操作
  只看余量      点「只查一轮」。即使勾了自动选课，这个按钮也不会提交。
  仅提醒        不勾自动选课，点「开始提醒监控」。发现可选班级后提醒并停止。
  按顺序选课    两门都有余量且有先后要求时使用。核对清单后点「确认并开始选课」。
                前一门满员时会等待，成功或确认已选后才处理下一门。
  自动选课      可同时等多门课。勾「监控时自动选课，明确失败后重试」，
                点「开始自动选课」。某门满员会先看下一门，之后再轮查。
  后两种会在真实教务页提交选课。不要把测试课程留在队列里。
  同一课程编号下的班级互为备选，选中一个后会停止其余备选。

常用设置
  默认开快速模式，查询间隔 2 秒，可填 1 秒及以上的整数。
  切栏、翻页、查询和提交共用保护额度。每 10 秒最多 6 次，每分钟最多 24 次。
  这是本页助手的操作上限。并非校方公布的限额，实际间隔可能更长。
  选课中心原有「开始时间」按电脑当地时间填写。入口预约面板统一按北京时间填写。
  保持电脑唤醒、页面打开和登录有效。不要另开窗口并行运行，也不要手动切栏。
  本轮未显示公选课或跨专业选课时，请核对批次和开放时间，再点「重新识别」。
  「专业内跨年级选课」与「跨专业选课」是两个不同的栏目。

换电脑、未装脚本或显示旧版
  需 Windows 10/11、.NET Framework 4.8、Microsoft Edge 和篡改猴（Tampermonkey）。
  先在 Edge 官方扩展商店安装或启用篡改猴。确认扩展允许在海大教务网站运行。
  双击 Haida.exe →「复制油猴脚本」。本操作会替换剪贴板里的内容。
  在油猴管理面板找到已有「海大选课助手」并编辑。首次安装则点「添加新脚本」。
  全选编辑器内容，粘贴并按 Ctrl + S。只保留一份已启用的同名脚本。
  打开新的选课页，核实右侧版本为 @VERSION@。旧标签页可能仍是上一次加载的版本。
  若不使用 EXE，可用记事本打开「油猴脚本\haida.user.js」全选复制。
  不要直接双击 .js 文件，Windows 可能会把它交给系统脚本宿主。

常见问题
  一键运行没打开    先确认已完整解压，Haida.exe 和 BAT 位于同一文件夹。
                    若系统不允许运行本地程序，不要关闭安全保护。可手动在 Edge 打开
                    https://jxgl.hainanu.edu.cn/jsxsd/framework/xsMainV.htmlx
  看不到面板        检查 Edge 使用的个人资料、扩展是否启用以及当前页面是否在学校选课流程中。
  系统繁忙          助手会延长等待。遇到频率警告、验证码或登录失效时停止并人工处理。
  想取消            倒计时中点「取消预约」，运行中点「停止」。已发出的请求不能撤回，停止不会退课。
  已选或结果不明    先查学校「选课结果」，确认具体教学班。不要盲目再次提交。

压缩包入口
  一键运行.bat    直接请求 Edge 打开海大教务页，不会登录或选课。
  Haida.exe       打开启动器，提供教务入口、演练、教程和复制脚本四个按钮。
  图文教程.pdf    按画面操作，包含公选课与跨专业选课的双课示例。
  离线演练.html   可直接用 Edge 打开。课程和名额均为虚构，不访问学校。
  油猴脚本        保存完整的 haida.user.js 源码，供安装和恢复。
  使用说明.txt    当前文件。

启动器未做商业代码签名，不读取账号、密码或浏览器登录数据，不会设置自启动。
脚本仅匹配 jxgl.hainanu.edu.cn 下的教务和选课页面。请自行登录并处理确认和验证码。
""".replace("@VERSION@", version)

STYLES = """
@page{size:A4;margin:0}
*{box-sizing:border-box}
html,body,h1,h2,h3,p,figure,ol{margin:0;padding:0}
html{font-family:"Microsoft YaHei UI","Microsoft YaHei",sans-serif;color:#123541;-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{background:white;line-height:1.66;font-size:16px}
.page{width:210mm;height:296.8mm;padding:42px 52px 65px;position:relative;page-break-after:always}
.page:last-child{page-break-after:auto}
.top,.bottom{display:flex;align-items:center;justify-content:space-between;font-weight:600;font-size:13px}
.top{height:32px;padding-bottom:11px;border-bottom:1px solid #cbdfdc;letter-spacing:1px}
.top span,.bottom span{color:#58747b;font-weight:500;letter-spacing:.6px}
.bottom{position:absolute;bottom:30px;left:52px;right:52px;border-top:1px solid #d0e2df;padding:12px 0 0;color:#09665e}
.stepno{display:inline-block;font:700 12px/19px Arial;letter-spacing:1.6px;color:#0a7369;text-transform:uppercase;margin:23px 0 6px}
h1{font-size:36px;letter-spacing:-.8px;line-height:1.4}
h2{font-size:21px;line-height:1.49;letter-spacing:-.2px}
h3{font-size:17px;line-height:1.55}
p{color:#374f59}
.lead{font-size:16px;margin:8px 0 0}
strong,b{font-weight:700;color:#123541}
em{font-style:normal;color:#06665d;font-weight:700}
.number{font-family:Arial,sans-serif;font-weight:700;font-size:14px;color:#006a5f;display:inline-block;vertical-align:1px;margin-right:12px;letter-spacing:1px}
.muted{font-size:13px;line-height:1.64;color:#577176}
.shot{display:block;background:white;width:100%;height:auto}
.frame{border:1px solid #bed6d2;padding:11px;border-radius:12px;overflow:hidden;background:white}
.frame img+img{margin-top:10px}
figcaption{font-size:13px;color:#597782;line-height:1.5;margin:8px 0 0}
.mast{background:#10323e;color:white;border-radius:18px;padding:29px 31px 27px;margin:23px 0 24px;position:relative;overflow:hidden}
.mast h1{font-size:40px;letter-spacing:1.7px;line-height:1.46;color:white}
.mast p{color:#cfe8e5;font-size:15px;margin-top:5px}
.mast .stepno{color:#91daca;margin:0 0 5px;letter-spacing:2px}
.mark{display:flex;align-items:center;gap:9px;position:absolute;right:31px;top:43px}
.mark i{display:block;width:16px;height:33px;border-radius:5px;border:1.5px solid #538889}
.mark i:nth-child(2){background:#74d6b4;border-color:#74d6b4}
.mark i:nth-child(5){background:#ffbf69;border-color:#ffbf69}
.row{display:grid;grid-template-columns:1fr 1fr;gap:23px;align-items:start}
.earlyGrid{margin-top:18px;grid-template-columns:328px 1fr;gap:27px}
.earlyGrid figure>.shot{border:1px solid #c2dbd9;border-radius:12px}
.earlyGrid .lines>div{padding:12px 0}
.earlyGrid .lines>div:first-child{padding-top:0}
.earlyGrid .lines img{margin-top:12px}
.earlyGrid .lines p{font-size:15px;line-height:1.65}
.first{grid-template-columns:377px 1fr;gap:24px;align-items:center}
.first figure{border:1px solid #cee0dd;border-radius:10px;overflow:hidden}
.lines>div{padding:15px 0;border-bottom:1px solid #d4e4e1}
.lines>div:first-child{padding-top:0}
.lines>div:last-child{padding-bottom:0;border:0}
.lines h3{margin-bottom:4px}
.lines p{font-size:15px;line-height:1.65}
.launch-steps{margin-top:26px}
.launch-steps h2,.rule-title{padding-bottom:10px;border-bottom:2px solid #0a7165}
.path{color:#07645d;background:#e9f6f1;padding:14px 17px;font-weight:700;border-radius:9px;font-size:15px;margin:14px 0}
.path span{margin:0 5px;font-weight:400;color:#508d83}
.strip{display:flex;align-items:flex-start;gap:15px;padding:13px 0;border-bottom:1px solid #dbe6e3}
.strip .number{margin:4px 0 0;min-width:22px}
.strip p{font-size:15px}
.strip strong{font-weight:700}
.note{margin-top:20px;background:#eaf6f2;border-left:4px solid #158879;padding:14px 18px;font-size:15px;line-height:1.7;color:#21554f}
.note strong{color:#075e53}
.amber{background:#fff5e2;border-color:#de922e;color:#624923}
.amber strong{color:#805211}
.navline{display:flex;justify-content:space-between;color:#42666c;font-size:13px;margin-top:25px}
.navline a{color:inherit;text-decoration:none;border-bottom:1px solid #90bdb6}
.pair{display:grid;grid-template-columns:299px 1fr;gap:23px;align-items:center;padding:19px 0 20px;border-bottom:1px solid #cddedb}
.pair .copy h2{font-size:19px;margin-bottom:7px}
.pair .copy p{font-size:15px;margin:5px 0}
.pair .copy .muted{font-size:13px}
.pair figure img{max-height:228px;object-fit:contain}
.pair.tight{padding:17px 0}
.pair.tight .copy p{margin-top:6px}
.pair.tight:last-of-type{border:0}
.pair.tight .copy{align-self:center}
.pair.tight .frame img+img{margin-top:4px}
.stack{margin-top:20px}
.stack h2{font-size:20px}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:24px;margin-top:23px;align-items:start}
.col{border-top:3px solid #0c756b;padding-top:13px}
.col.alt{border-color:#377496}
.col h2{margin-bottom:5px}
.col p{font-size:15px}
.col figure{margin:13px 0}
.tag{font-size:13px;font-weight:600;letter-spacing:.2px;color:#08766a;margin-bottom:5px}
.alt .tag{color:#345f83}
.lineguide{display:grid;grid-template-columns:28px auto;gap:5px;margin-top:9px;align-items:start}
.lineguide i{display:block;color:#0a6b62;font:bold 13px/23px Arial;background:#e9f4f1;border-radius:50%;text-align:center;height:23px;width:23px}
.lineguide p{font-size:15px;margin-top:-1px}
.choice{display:grid;grid-template-columns:1fr 1fr;margin-top:17px;background:#edf5f4;padding:13px 17px;gap:18px;font-size:14px}
.choice div+div{border-left:1px solid #c8deda;padding-left:17px}
.choice b{display:block;margin-bottom:2px}
.side{display:grid;grid-template-columns:1fr 314px;gap:25px;align-items:center;margin:23px 0 20px}
.side p{margin-top:6px;font-size:15px}
.side h2{font-size:19px}
.table{width:100%;border-collapse:collapse;font-size:15px}
.table th,.table td{text-align:left;vertical-align:top;line-height:1.58;padding:11px 10px;border-bottom:1px solid #d8e6e3}
.table th{color:#085c55;font-weight:700;background:#e9f5f1}
.table td:first-child{color:#133e45;font-weight:700;width:162px}
.table td:last-child{color:#415963}
.table.compact td,.table.compact th{padding:10px}
.checks{display:flex;flex-direction:column;gap:14px;counter-reset:steps;margin-top:18px}
.checks>div{display:grid;grid-template-columns:36px auto;gap:12px}
.checks>div::before{counter-increment:steps;content:counter(steps);font:bold 15px/32px Arial;border-radius:50%;color:#fff;background:#066a60;text-align:center;width:32px;height:32px;margin-top:1px}
.checks p{font-size:15px;margin-top:4px}
.block{margin-top:22px}
.block p{font-size:15px;margin-top:6px}
.footurl{font-family:Arial,sans-serif;font-size:14px;overflow-wrap:anywhere;color:#006b61;text-decoration:none;display:block}
.strip{padding:10px 0}
.launch-steps{margin-top:20px}
.navline{margin-top:17px}
.mast{padding:26px 31px}
.pair,.pair.tight{grid-template-columns:346px 1fr;padding:10px 0;gap:22px}
.pair .frame{padding:8px}
.pair .copy p{font-size:15px;line-height:1.58}
#p3 .note{margin-top:12px;padding:10px 15px}
#p4 .choice{margin-top:15px;padding:11px 17px}
#p4 .note{margin-top:15px;padding:11px 16px}
#p4 .col figure{margin:10px 0}
#p4 .cols{margin-top:18px}
#p5 .side .lines>div{padding:9px 0}
#p5 .side{margin:12px 0 14px}
#p5 .table.compact td{padding:8px 10px}
#p5 .side p{line-height:1.57}
"""
def render(base, target, browser):
    def shot(n):
        encoded=base64.b64encode((base/(n+'.png')).read_bytes()).decode('ascii')
        return '<img class="shot" alt="'+n+'" src="data:image/png;base64,'+encoded+'">'
    def frame(*images):
        return '<figure class="frame">'+''.join(shot(n) for n in images)+'</figure>'
    def page(no,name,body):
        return f'''<section class="page" id="p{no}">
          <div class="top">海大选课助手　·　图文教程<span>{name}</span></div>
          <div class="content">{body}</div>
          <div class="bottom">HAIDA　 /　 2.5.1<span>Windows 版　　{no:02} / 06</span></div></section>'''
    pages=[]
    pages.append(page(1,'快速开始',f'''
      <div class="mast"><div class="stepno">WINDOWS　 /　 VERSION 2.5.1</div>
      <h1>海大选课助手</h1><p>打开教务页，找到课程，核对后再决定是否提交。</p>
      <div class="mark"><i></i><i></i><i></i><i></i><i></i></div></div>
      <div class="row first">
        <figure>{shot('launcher')}</figure>
        <div class="lines">
          <div><h3>日常用「一键运行.bat」</h3><p>先将 ZIP 全部解压。双击批处理文件，直接用 Edge 打开海大教务首页。</p></div>
          <div><h3>第一次用，先打开 Haida.exe</h3><p>点「离线演练」可练习预约和选课。这里的课程、教师和余量都是虚构的。</p></div>
        </div>
      </div>
      <div class="launch-steps"><h2>进入真实选课页面</h2>
        <div class="path">登录教务系统 <span>→</span> 入口选择 <span>→</span> 选课轮次 <span>→</span> 学生选课</div>
        <div class="strip"><span class="number">01</span><p><strong>使用已安装油猴脚本的 Edge 个人资料。</strong> 在学校页面自行完成登录和验证码。启动器不会读取或保存账号密码。</p></div>
        <div class="strip"><span class="number">02</span><p><strong>入口就能提前填课。</strong> 登录后看到「入口选择」或「选课轮次」，直接在右侧面板填课。预约步骤见第 2 页。</p></div>
        <div class="strip"><span class="number">03</span><p><strong>如果登录后是常规首页，</strong> 依次进入「培养管理 → 选课管理 → 学生选课中心」。已有课程列表时，也可直接按第 3 页搜索。</p></div>
      </div>
      <div class="note amber"><strong>真实提交提醒　</strong>在学校页面确认自动选课后，助手会实际点击选课。试用请打开「离线演练.html」，或选「只查一轮」。</div>
      <div class="navline"><a href="#p2">02　提前预约</a><a href="#p3">03　跨栏加课</a><a href="#p4">04　选择模式</a><a href="#p5">05　设置与核对</a><a href="#p6">06　安装与排查</a></div>'''))
    pages.append(page(2,'入口预约',f'''
      <div class="stepno">01　 /　 登录后先填课</div>
      <h1>从入口预约，到点自动进入选课</h1>
      <p class="lead">右侧出现「提前填课」就能准备。下图用虚构轮次和课程演示，正式选课请核对学校页面。</p>
      <div class="row earlyGrid">
        <figure>{shot('early')}<figcaption>模拟入口。上移或下移可调整选课顺序。</figcaption></figure>
        <div class="lines">
          <div><h3>01　核对轮次和北京时间</h3><p>在「入口选择」点<em>读取轮次时间</em>。在「选课轮次」可直接选择。还没公布轮次时可以手填时间，到点只进入唯一开放的轮次。</p></div>
          <div><h3>02　每门课单独添加</h3><p>填编号或完整课名，选栏目，点「加入预约」。同课多班时加教师、分组或教学班号。多个班同时匹配时，助手会停下，请补充条件。</p></div>
          <div><h3>03　选模式，核对后确认</h3><p>默认「只查一轮」不会提交。要实际选课，选择轮流监控或按顺序自动选课，点<em>核对预约</em>，再点<em>确认自动选课</em>。已开放时留空时间会立即开始。</p></div>
          <div><h3>04　确认倒计时已经出现</h3><p>到点后助手进入轮次并匹配班级。等待时可点「取消预约」。校方弹窗或验证需要你亲自处理。</p>{shot('timer')}</div>
        </div>
      </div>
      <div class="note amber"><strong>预约期间</strong>　保持电脑唤醒、时间准确、页面开启和登录有效。刷新会取消倒计时。开选前不会定时访问学校。进入后若只显示学分情况，助手会等候并最多更新一次选课页。结束请查学校「选课结果」。</div>'''))
    pages.append(page(3,'跨栏目加课',f'''
      <div class="stepno">02　 /　 建立队列</div>
      <h1>把公选课和跨专业课放进同一队列</h1>
      <p class="lead">打开「离线演练.html」，在右侧面板跟着做。示例选的是世界史和工业设计。</p>
      <div class="pair"><div class="copy"><h2><span class="number">01</span>先找公选课</h2>
        <p>输入<strong>世界史</strong>，点「公选课」。也可以先选栏目，填好课程名或编号后点「搜索」。同名班级多时再填教师。</p>
        <p>不确定课程在哪一栏时，可用「自动找课」逐栏查找。有匹配项时会停下，点「继续查下一栏」可继续找。</p>
      </div>{frame('lookup')}</div>
      <div class="pair tight"><div class="copy"><h2><span class="number">02</span>点「＋ 加入监控」</h2>
        <p>核对 <strong>HIS03</strong>、01 班、唐老师和上课时间。加入后点「＋ 继续加课」，原有目标会保留。</p>
      </div>{frame('public')}</div>
      <div class="pair tight"><div class="copy"><h2><span class="number">03</span>再加一门跨专业课</h2>
        <p>输入 <strong>DES01</strong>，点「跨专业选课」，把工业设计加入队列。点「队列 2」查看两门课，用上下箭头调整优先级。</p>
        <p class="muted">同编号的班级互为备选，选中一个就停止其他备选。刷新页面会清空队列。</p>
      </div>{frame('queue','actions')}</div>
      <div class="pair tight"><div class="copy"><h2><span class="number">04</span>先点「只查一轮」</h2>
        <p>看两张卡片上的栏目、教师、余量和时间。确认下方出现「未提交选课」再继续。</p>
      </div>{frame('preview_msg')}</div>
      <div class="note"><strong>遇到「本轮未显示」　</strong>核对批次与开放时间后点「重新识别」。专业内跨年级和跨专业是不同栏目。开放前请勿把相似栏目当成目标栏目。</div>'''))
    pages.append(page(4,'选择运行方式',f'''
      <div class="stepno">03　 /　 开始之前</div>
      <h1>要排队选课，还是轮流等空位？</h1>
      <p class="lead">两门都有余量、先后顺序很重要时选左边。多门都在等余量时选右边。</p>
      <div class="cols">
        <div class="col">
          <div class="tag">方式 A　/　前一门优先</div><h2>按顺序选课</h2>
          <p>先处理排在最前面的课程。前一门满员时，后面的课程会等待。</p>
          {frame('review')}
          <div class="lineguide"><i>1</i><p>先用 ↑ ↓ 排好顺序，再点队列下方的「按顺序选课」。</p></div>
          <div class="lineguide"><i>2</i><p>核对门数、班级、先后顺序和开始时间，确认无误后点<strong>「确认并开始选课」</strong>。</p></div>
          <div class="lineguide"><i>3</i><p>上一门收到成功回执或已明确显示已选后，才会继续下一门。无需再勾自动选课。</p></div>
        </div>
        <div class="col alt">
          <div class="tag">方式 B　/　有空位先选</div><h2>自动监控选课</h2>
          <p>按列表轮查各门课程。某一门满员时先看下一门，后续再复查。</p>
          {frame('auto')}
          <div class="lineguide"><i>1</i><p>勾选「监控时自动选课，明确失败后重试」，按钮会变成<strong>「开始自动选课」</strong>。</p></div>
          <div class="lineguide"><i>2</i><p>点击该按钮后会实际提交。条件不符、结果不明或出现验证时，请按提示处理。</p></div>
        </div>
      </div>
      <div class="choice">
        <div><b>只看一次，不提交</b>点「只查一轮」。即使已勾自动选课，这个按钮也只查询。</div>
        <div><b>持续等余量，只提醒</b>不勾自动选课，点「开始提醒监控」。发现可选班级会提醒并停止。</div>
      </div>
      <div class="note amber"><strong>停止不会退课。</strong>点「停止」可以取消后续操作。已经发出的选课请求无法撤回，仍需到学校「选课结果」核对。</div>'''))
    pages.append(page(5,'设置与结果',f'''
      <div class="stepno">04　 /　 时间与回执</div>
      <h1>设好开始时间，知道什么时候该停</h1>
      <div class="side">
        <div class="lines">
          <div><h2>设好定时，还要点启动</h2><p>按电脑本地时间填写，留空立即开始。点击启动或确认按钮，看到倒计时才算进入等待。</p></div>
          <div><h3>默认间隔 2 秒，快速模式开启</h3><p>可填 1 秒及以上的整数。助手会利用等待时间切栏。轮查多门课时，每门课复查一次可能要更久。</p></div>
          <div><h3>只留一个运行中的选课页</h3><p>保持电脑唤醒、页面打开、登录有效。运行期间请勿刷新或手动切栏。</p></div>
        </div>{frame('settings')}
      </div>
      <table class="table compact">
        <tr><th>页面提示</th><th>接下来怎么做</th></tr>
        <tr><td>操作限速保护</td><td>等倒计时结束。切栏、查询、翻页和提交合计最多 6 次 / 10 秒、24 次 / 分钟。这是助手的保护值，学校仍可能限制访问。</td></tr>
        <tr><td>系统繁忙、已满</td><td>助手会放慢重试或等待余量。若显示时间冲突、资格不符，请核实课表和学校要求。</td></tr>
        <tr><td>频繁、验证码、掉线</td><td>停止操作，按学校提示等待、验证或重新登录。复核选课结果后，再手动启动仍需要的课程。</td></tr>
        <tr><td>结果不明、需检查</td><td>不要重复提交。核对教学班后，再决定是否重新添加目标。</td></tr>
      </table>
      <div class="side" style="margin:21px 0 0">
        <div><h2>最后，核对学校的记录</h2><p>到「选课结果」逐门对照课程编号、班级、任课教师和上课时间。右图是虚构数据的演示回执。</p></div>
        {frame('success')}
      </div>'''))
    pages.append(page(6,'安装与排查','''
      <div class="stepno">05　 /　 备用步骤</div>
      <h1>换电脑或面板没出现怎么办？</h1>
      <p class="lead">已看到 2.5.1 面板可直接使用。换电脑、换 Edge 个人资料或恢复脚本时才需要这页。</p>
      <div class="checks">
        <div><div><h3>确认运行环境</h3><p>Windows 10 / 11、.NET Framework 4.8 和 Microsoft Edge。真实页面还需要篡改猴（Tampermonkey）。先在 Edge 官方扩展商店安装或启用它。</p></div></div>
        <div><div><h3>复制包内的脚本</h3><p>双击 Haida.exe，点「复制油猴脚本」，这会替换当前剪贴板。也可用记事本打开「油猴脚本」文件夹中的 haida.user.js，按 Ctrl + A、Ctrl + C。请勿直接双击 .js 文件。</p></div></div>
        <div><div><h3>在油猴编辑器保存</h3><p>打开油猴管理面板，编辑已有的「海大选课助手」。初次安装则添加新脚本。全选编辑器内容，按 Ctrl + V 粘贴，再按 Ctrl + S 保存。只保留一份已启用的同名脚本。</p></div></div>
        <div><div><h3>回到 Edge 确认版本</h3><p>核对油猴中显示的名称和 2.5.1 版本，打开新的选课批次页面查看助手。旧标签页可能仍运行旧版。刷新前请先记下待选班级。</p></div></div>
      </div>
      <div class="block"><h2 class="rule-title">打不开时按现象排查</h2>
      <table class="table">
        <tr><td>双击 BAT 没反应</td><td>先完整解压 ZIP。确认「一键运行.bat」与 Haida.exe 在同一层，且未单独改名。也可以直接用 Edge 打开下方教务链接。</td></tr>
        <tr><td>启动器被拦截</td><td>启动器未做商业代码签名。请保留系统安全设置，按上方记事本方式复制脚本。教程和演练可直接打开。</td></tr>
        <tr><td>能登录但没面板</td><td>检查是否使用正确的 Edge 个人资料，脚本是否启用，油猴能否在教务域名运行，以及是否在入口选择、轮次或学生选课页。</td></tr>
      </table></div>
      <div class="note"><strong>海大教务入口</strong>　登录和验证请在学校页面自行完成。
      <a class="footurl" href="https://jxgl.hainanu.edu.cn/jsxsd/framework/xsMainV.htmlx">https://jxgl.hainanu.edu.cn/jsxsd/framework/xsMainV.htmlx</a></div>
      <div class="block"><p class="muted">本工具为个人辅助工具，使用时请遵守学校选课规定。离线演练使用虚构数据，无法预测真实名额、开放范围、响应时间或录取结果。</p></div>'''))
    html='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>海大选课助手 · 图文教程 2.5.1</title><style>'+STYLES+'</style></head><body>'+''.join(pages)+'</body></html>'
    (base/'manual.html').write_text(html,encoding='utf-8')
    doc=browser.new_page(viewport={'width':960,'height':1250},device_scale_factor=1)
    doc.route('**/*',lambda r:r.abort())
    doc.set_content(html,wait_until='load')
    doc.emulate_media(media='print')
    doc.evaluate('document.fonts.ready.then(()=>true)')
    measurements=doc.locator('section.page').evaluate_all("""ps=>ps.map(p=>{
      const box=e=>e.getBoundingClientRect();
      return {gap:Math.round(box(p.querySelector('.bottom')).top-box(p.querySelector('.content')).bottom),
              overflow:p.scrollWidth-p.offsetWidth,images:[...p.querySelectorAll('img')].every(e=>e.complete&&e.naturalWidth>0)}
    })""")
    print('Layout:',measurements)
    doc.pdf(path=target,format='A4',print_background=True,prefer_css_page_size=True,
            display_header_footer=False,tagged=True,outline=True)
    doc.close()
    with fitz.open(target) as pdf:
        assert pdf.page_count==6,pdf.page_count
        for ix,text in enumerate(['日常用','核对预约','工业设计','确认并开始选课','操作限速保护','复制油猴脚本']):
            assert text in pdf[ix].get_text().replace(' ','').replace('\n',''),(ix,text)
        assert sum(len(page.get_links()) for page in pdf)>=6
    assert all(page['gap']>=8 and page['overflow']==0 and page['images'] for page in measurements),measurements
