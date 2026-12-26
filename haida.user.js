// ==UserScript==
// @name         海大选课助手
// @namespace    local.hainanu.course
// @version      2.2.0
// @description  按名称、编号或老师搜索，排序后逐门选课，核对学校回执，也可只查余量
// @match        https://jxgl.hainanu.edu.cn/jsxsd/framework/*
// @match        https://jxgl.hainanu.edu.cn/jsxsd/xsxk/*
// @match        https://jxgl.hainanu.edu.cn/jsxsd/xsxkkc/*
// @downloadURL  none
// @updateURL    none
// @noframes
// @grant        none
// @run-at       document-idle
// ==/UserScript==
(() => {
 'use strict';
 if (top !== self || /登录/.test(document.title)) return;
 const isCourse=d=>/\/jsxsd\/xsxk(?:kc)?\//i.test(d.location.pathname);
 const visible=e=>e.getClientRects().length>0 && e.ownerDocument.defaultView.getComputedStyle(e).visibility==='visible';
 function docs(d){
   const all=[d];
   for(const frame of d.querySelectorAll('iframe,frame')){
     if(visible(frame)&&frame.contentDocument) all.push(...docs(frame.contentDocument));
   }
   return all;
 }
 // React to portal tab switches and frame navigation without refreshing the page.
 if(isCourse(document))init(document);
 else if(/\/jsxsd\/framework\//i.test(location.pathname)){
   const hint=document.createElement('div');
   hint.style.cssText='position:fixed;right:12px;top:42px;z-index:2147483645';
   hint.attachShadow({mode:'open'}).innerHTML=`<details style="background:#095e62;color:white;font:14px/1.65 system-ui;padding:8px 12px;border-radius:10px;max-width:260px">
     <summary style="cursor:pointer">海大选课助手 · 使用说明</summary>
     请进入「培养管理 → 选课管理 → 学生选课中心」，选择批次并进入选课。进入选课后，在助手中直接搜索课程。若另开窗口，请在新窗口操作。
     </details>`;
   document.body.append(hint);
   const seen=new WeakSet();
   let current=null, dispose, job;
   function schedule(){
     if(!job)job=setTimeout(()=>{job=null;syncPortal()},100);
   }
   function syncPortal(){
     const ds=docs(document);
     for(const d of ds){
       if(seen.has(d))continue;
       seen.add(d);
       d.addEventListener('load',e=>{if(e.target?.matches?.('iframe,frame'))schedule()},true);
       new MutationObserver(schedule).observe(d,{subtree:true,childList:true,attributes:true,attributeFilter:['class','style','hidden','src']});
     }
     const root=ds.find(d=>isCourse(d)&&!/登录/.test(d.title))||null;
     if(root===current)return;
     dispose?.();
     current=root;
     hint.hidden=!!root;
     dispose=root?init(root):null;
   }
   syncPortal();
 }
 function init(root){
  const host=document.createElement('div');
  host.style.cssText='position:fixed;right:12px;top:28px;z-index:2147483646';
  document.body.append(host);
  const ui=host.attachShadow({mode:'open'});
  ui.innerHTML=`
  <style>
    *{box-sizing:border-box}
    details{width:min(382px,95vw);color:#183747;background:#fff;box-shadow:0 4px 30px #0123;border:1px solid #dbe8e7;
      font:14px/1.55 system-ui,"Microsoft YaHei",sans-serif;border-radius:14px;overflow:hidden;text-align:left}
    details:not([open]){width:auto}summary{background:#075859;color:white;font-weight:650;cursor:pointer;padding:12px 14px}
    main{padding:12px 14px;max-height:calc(100vh - 98px);overflow:auto;overscroll-behavior:contain}
    button,input{font:inherit;border-radius:8px}button{background:#e8f3f1;color:#125757;font-weight:600;border:0;cursor:pointer;padding:7px 9px}
    button:hover:not(:disabled){filter:brightness(.95)}button:disabled{opacity:.52;cursor:default}
    input{accent-color:#07635d;border:1px solid #b9cdcf;padding:6px;color:#12384a;background:#fff;max-width:100%}
    input[type=checkbox]{vertical-align:middle;margin-right:5px}input[type=number]{width:78px}
    label{display:block;margin:6px 0}.line{display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap}
    small{display:block;font-size:12px;color:#526c76;line-height:1.55}#queue,#items{max-height:min(218px,29vh);overflow:auto;overscroll-behavior:contain}
    #items button,article{display:block;width:100%;text-align:left;border:1px solid #dbe7e8;margin:7px 0;background:#fff;padding:8px 9px;border-radius:8px;overflow-wrap:anywhere}
    article button{font-size:12px;padding:3px 7px;margin-left:4px}article strong{display:block;max-width:228px;font-size:13px}
    [data-tone=good]{border-left:4px solid #0d8b70!important}[data-tone=bad]{border-left:4px solid #cd6432!important}
    [data-tone=bad] small:last-child{color:#994225}[data-tone=good] small:last-child{color:#075c4b}
    #run{color:white;background:#08665d;flex:1}#stop{background:#ffece8;color:#913b2a}#actions{margin:10px 0}
    #pick{background:#075859;color:white}#autoLabel{font-weight:600}
    output{display:block;background:#edf5f5;overflow-wrap:anywhere;border-radius:8px;padding:9px 10px;margin-top:8px;font-size:13px;white-space:pre-line}
    #intervalNote{margin:3px 0}#date{width:100%}#events{margin-top:6px}#events small{font-size:11px;padding-top:4px}
    [hidden]{display:none!important}
    #lookup{padding:0 0 9px;border-bottom:1px solid #dae7e6;margin-bottom:10px}
    select{font:inherit;min-width:0;padding:6px 4px;border:1px solid #b9cdcf;color:#183747;background:#fff;border-radius:8px}
    #lookup label{font-size:12px;font-weight:600;margin:0 0 4px;color:#446470}
    #keyword{width:100%;margin-bottom:7px}
    .searchRow{display:grid;grid-template-columns:minmax(86px,1fr) minmax(85px,1.1fr) auto;gap:6px}
    #teacher{width:100%;min-width:0}
    #search{background:#075859;color:white;min-width:57px}
    #pick{background:#e8f3f1;color:#125757}
    #feedback{font-size:12px;overflow-wrap:anywhere;margin-top:7px;color:#245953}
    #feedback[data-error=yes]{color:#993c23}
    #browse{border-bottom:1px solid #dbe8e7;margin:0 0 9px;padding-bottom:8px}
    #browse .line{justify-content:flex-start;gap:4px;margin:4px 0 0}
    #browse .line button,#cancelSearch{font-size:12px;padding:4px 8px}
    #cancelSearch{margin-top:5px}#hideResults{margin-left:auto}
    #items button{padding:7px 9px;margin:5px 0}#items button small{margin-top:2px}
    #items .add{float:right;border-radius:9px;background:#e3f3ef;font-size:12px;padding:2px 6px;margin-left:4px}
    input:focus-visible,select:focus-visible,button:focus-visible{outline:2px solid #17817e;outline-offset:1px}
    #items button:disabled{opacity:.72}
    #manage{padding:1px 0 5px}
    #queue{max-height:min(250px,34vh);scrollbar-gutter:stable}
    #queue:empty{display:none}
    #queue article .line{display:grid;grid-template-columns:minmax(0,1fr) auto}
    #queue article{padding:7px 8px;margin:6px 0}
    #queue article strong{max-width:none;line-height:1.55}
    #queue article button{min-height:26px;min-width:26px;padding:2px 6px}
    #queue article[data-current=yes]{outline:2px solid #0b806d;outline-offset:-2px}
    #queue article small{font-size:12px}
    #queue article small:last-child{font-weight:600;margin-top:2px}
    #queueActions{display:flex;gap:7px;margin:8px 0 5px}
    #batch,#batchYes{background:#06675d;color:white;flex:1;min-height:37px}
    #more{color:#075859;border:1px dashed #83b7ac;background:#f5fcfa}
    #toQueue{font-weight:700;color:#075859}
    #how{margin:6px 0 0}
    #review{border-radius:10px;background:#eef8f4;padding:10px;margin-bottom:8px}
    #review h3{font-size:15px;margin:0 0 4px}
    #review p{margin:5px 0;font-size:13px}
    #review .line{margin-top:9px}
    #reviewTotal{color:#075859;font-weight:650}
    #review label{margin:6px 0 0;color:#35575d;font-size:12px}
    #progress{font-size:12px;color:#075859;font-weight:650}
    #run[data-submit=yes]{background:#075859;color:#fff}
    #run[data-submit=no]{background:#dcefeb;color:#105f56}
    #modeHint{padding-left:1px}
    #stop:enabled{padding-left:15px;padding-right:15px}
    #events{overflow-wrap:anywhere}
    #events small:first-child{color:#245957}
    #running{display:flex;position:sticky;top:-12px;z-index:2;background:#fff;align-items:center;justify-content:space-between;padding:5px 0 8px;gap:7px}
    #running button{color:#88271f;background:#ffede8;flex-shrink:0}
    main[data-review=yes] #queue{max-height:min(270px,38vh)}
    main[data-review=yes] #queue article button{display:none}
    main[data-review=yes] #queue article strong{max-width:none}
    #queueActions button,#actions button{white-space:nowrap}
    #browse .line{flex-wrap:wrap}
    #items button:focus-visible{outline-offset:-2px}
    @media(max-width:370px){#queueActions button{font-size:13px}#queue article .line{display:flex}#queue article strong{font-size:12px}}
    .sep{border-top:1px solid #dfebeb;margin:9px 0}
  </style>
  <details open><summary>海大选课助手 · 2.2.0</summary>
  <main>
    <div id="running" hidden><b id="progress"></b><button id="pause">停止</button></div>
    <section id="review" hidden aria-label="核对选课顺序">
      <h3>核对选课顺序</h3>
      <div id="reviewTotal"></div>
      <p>确认后会在学校系统实际选课。按下方顺序逐门处理，上一门成功或已选后立即查下一门。同编号只选一个班。</p>
      <small id="reviewNote"></small>
      <div class="line"><button id="backEdit">返回修改</button><button id="batchYes">确认并开始选课</button></div>
    </section>
    <section id="lookup" aria-label="搜索课程">
      <label for="keyword">课程名称或编号</label>
      <input id="keyword" type="search" autocomplete="off" placeholder="输入课程名称或编号，按回车搜索">
      <div class="searchRow">
        <select id="scope" aria-label="选课栏目">
          <option value="">当前栏目</option><option value="getBxxkxx">必修选课</option><option value="getXxxk">选修选课</option><option value="getKnjxk">专业内跨年级选课</option>
        </select>
        <input id="teacher" type="search" aria-label="上课教师" placeholder="教师（可选）" autocomplete="off">
        <button id="search">搜索</button>
      </div>
      <div id="feedback" role="status">可只填教师。未打开课程列表时，默认查必修。</div>
      <button id="cancelSearch" hidden>取消搜索</button>
    </section>
    <section id="browse" hidden>
      <div id="items"></div>
      <div class="line"><button id="backPage">上一页</button><button id="nextPage">下一页</button><button id="toQueue" hidden>查看队列</button><button id="hideResults">收起结果</button></div>
    </section>
    <div class="line" id="manage"><button id="pick">从课表添加</button><b id="count">0 个目标</b><button id="clear">清空</button></div>
    <div id="queue"></div>
    <div id="queueActions" hidden>
      <button id="more">＋ 继续加课</button><button id="batch">按顺序选课</button>
    </div>
    <small id="how">用 ↑ ↓ 排序，同编号互为备选。刷新会清空队列。</small>
    <section id="settings">
      <div class="sep"></div>
      <div class="line"><label>查询间隔 <input id="seconds" type="number" min="1" step="1" value="5" required> 秒</label><button id="preview">只查一轮</button></div>
      <small id="intervalNote">只查一轮不提交。顺序选课成功即继续，重试按间隔等待。</small>
      <label>开始时间（留空立即）<input id="date" type="datetime-local" step="1"></label>
      <label id="autoLabel"><input type="checkbox" id="auto">监控时自动选课，明确失败后重试</label>
      <small id="modeHint"></small>
      <div class="line" id="actions"><button id="run">开始提醒监控</button><button id="stop" disabled>停止</button></div>
    </section>
    <output aria-live="polite">搜索后点班级加入队列，再点「按顺序选课」。</output>
    <div id="events"></div>
  </main></details>`;
  const $=s=>ui.querySelector(s), summary=$('summary'), items=$('#items'), queue=$('#queue');
  const norm=s=>String(s??'').trim().replace(/\s+/g,' '), clean=s=>norm(s).replace(/\s/g,'');
  const text=e=>norm(e?.innerText||e?.value||e?.getAttribute('aria-label')||e?.title);
  const clock=()=>new Date().toLocaleTimeString('zh-CN',{hour12:false});
  const many=(el,selector)=>Array.from(el.querySelectorAll(selector)).filter(visible);
  const enabled=e=>!!e&&visible(e)&&!e.closest(':disabled,[aria-disabled=true],.disabled,.paginate_button_disabled,[inert]')&&e.ownerDocument.defaultView.getComputedStyle(e).pointerEvents!=='none';
  const node=(tag,value)=>{const e=document.createElement(tag);e.textContent=value;return e};
  const tabs=new Map([['getBxxkxx','必修选课'],['getXxxk','选修选课'],['getKnjxk','专业内跨年级选课']]);
  const getKind=d=>d.location.pathname.split('/').pop();
  const isList=d=>/^\/jsxsd\/xsxkkc\//i.test(d.location.pathname)&&tabs.has(getKind(d));
  const classDocs=()=>docs(root).filter(isList);
  function current(){
    const all=classDocs();
    if(all.length!==1)throw Error('请打开必修、选修或专业内跨年级的课程列表。');
    return all[0];
  }
  function grid(d){
    const all=many(d,'table#dataView');
    if(all.length!==1)throw Error('未找到唯一课程表，请等待页面加载。');
    return all[0];
  }
  function searchFields(d){
    const code=many(d,'input#kcxx'), teacher=many(d,'input#skls');
    const buttons=many(d,'span,button,input[type=button],input[type=submit],a,[role=button]')
      .filter(b=>clean(text(b))==='查询'&&!b.closest('table#dataView')&&
        (b.tagName!=='SPAN'||(!b.parentElement.closest('button,a,[role=button]')&&!b.childElementCount)));
    if(code.length!==1||teacher.length>1||buttons.length!==1||!enabled(buttons[0])||!enabled(code[0]))
      throw Error('未找到唯一的课程编号框和查询按钮，请检查栏目筛选条件。');
    return {code:code[0],teacher:teacher[0],button:buttons[0]};
  }
  function read(d){
    const table=grid(d);
    const header=table.tHead?.rows[table.tHead.rows.length-1]||table.rows[0];
    const names=Array.from(header?.cells||[],c=>clean(c.textContent));
    if(['课程编号','课程名称','上课教师','上课时间','剩余容量','时间冲突','操作'].some(h=>names.filter(v=>v===h).length!==1))
      throw Error('课表列已变化，无法可靠判断班级、余量或时间冲突。');
    const rows=[];
    for(const tr of table.querySelectorAll(':scope > tbody > tr')){
      if(!visible(tr)||tr.cells.length!==names.length||tr.querySelector('table'))continue;
      const cell=h=>tr.cells[names.indexOf(h)], value=h=>norm(cell(h)?.innerText);
      const code=value('课程编号'), name=value('课程名称'), teacher=value('上课教师');
      if(!code||!name)continue;
      const group=value('分组名'), joint=value('合班名称'), time=value('上课时间'), place=value('上课地点');
      const kind=getKind(d), label=[name,group,teacher].filter(Boolean).join(' · ');
      const detail=[joint,time,place].filter(Boolean).join(' · ');
      const identity=JSON.stringify([kind,code,name,teacher,group,joint,time,place,value('上课校区'),value('开课单位'),value('教学班号')]);
      const raw=clean(value('剩余容量')), left=/^\d+人?$/.test(raw)?parseInt(raw,10):NaN;
      const conflict=!/^(无冲突|不冲突|否|无|--?|—)?$/.test(clean(value('时间冲突')));
      const controls=many(cell('操作'),'a,button,[role=button],input[type=button],input[type=submit]').filter(e=>clean(text(e))==='选课');
      const action=controls.length===1?controls[0]:null;
      // Retain only an in-memory equality check for two otherwise identical rows.
      const actionRef=action?.getAttribute('href')||'';
      const ref=actionRef.length>20?actionRef:'';
      const chosen=/^(选中|已选|已选中|已选课|选课成功|退选|退课)$/.test(clean(value('操作')));
      const status=chosen?'已选':conflict?'时间冲突':!Number.isSafeInteger(left)?'余量不明':
        left===0?'已满':!enabled(action)||/已满|不可选|未开放|未开始|退课|退选/.test(value('操作'))?'暂不可选':'可选';
      const state=status+(Number.isSafeInteger(left)?' · 余量 '+left:'');
      const tone=conflict?'bad':status==='可选'||chosen?'good':'';
      rows.push({d,tr,action,code,name,teacher,kind,identity,ref,label,detail,state,tone,chosen,ready:status==='可选',conflict});
    }
    return rows;
  }
  const same=(target,row)=>target.identity===row.identity&&(!target.ref||target.ref===row.ref||row.chosen);
  const targets=[];
  let searchPage=null, reviewing=false;
  function searchHint(s,error=false){
    $('#feedback').textContent=s;
    $('#feedback').dataset.error=error?'yes':'no';
  }
  function closeResults(clear=true){
    items.replaceChildren();searchPage=null;$('#browse').hidden=true;
    if(clear)searchHint('可只填教师。未打开课程列表时，默认查必修。');
  }
  function targetButtons(){
    for(const b of items.children){
      const r=b.rowData;
      if(!r)continue;
      const exists=targets.some(t=>same(t,r));
      b.disabled=!!active||exists||r.chosen;
      b.querySelector('.add').textContent=exists?'已添加':r.chosen?'已选':'＋ 加入监控';
    }
  }
  let active=null, originalTitle, flashing;
  function alertRow(r){
    clearAlert();
    originalTitle=document.title;document.title='【选课提醒】'+originalTitle;
    r.tr.scrollIntoView({block:'center'});
    flashing=r.tr.animate?.([{outline:'3px solid #f1a61d'},{outline:'3px solid transparent'}],{duration:1200,iterations:6});
    $('details').open=true;
  }
  function clearAlert(){
    flashing?.cancel();flashing=null;
    if(originalTitle!==undefined&&document.title.startsWith('【选课提醒】'))document.title=originalTitle;
    originalTitle=undefined;
  }
  function status(message,mode){
    if(mode)summary.textContent='海大选课助手 · '+mode;
    $('output').textContent=message;
  }
  function note(s){
    const log=$('#events');log.prepend(node('small',clock()+'  '+s));
    while(log.children.length>4)log.lastChild.remove();
  }
  function updateMode(){
    const automatic=$('#auto').checked;
    $('#run').textContent=automatic?'开始自动选课':'开始提醒监控';
    $('#run').dataset.submit=automatic?'yes':'no';
    $('#modeHint').textContent=automatic
      ?'将轮流检查所有目标，有余量时实际提交。若要严格按序，请用「按顺序选课」。'
      :'提醒监控只提示余量。直接选课请用「按顺序选课」，或勾选上方自动选课。';
    $('#batch').textContent='按顺序选课';
  }
  function moveTarget(t,delta){
    if(active||reviewing)return;
    const i=targets.indexOf(t),next=i+delta;
    if(i<0||next<0||next>=targets.length)return;
    targets.splice(i,1);targets.splice(next,0,t);
    display();queue.children[next]?.scrollIntoView({block:'nearest'});
    status('已移动到第 '+(next+1)+' 项。','已排序');
  }
  function showQueue(){
    if(active||reviewing)return;
    closeResults();display();
    $('#manage').scrollIntoView({block:'start'});
    $('#batch').focus({preventScroll:true});
  }
  $('#auto').onchange=updateMode;
  $('#toQueue').onclick=showQueue;
  $('#more').onclick=()=>{
    if(active||reviewing)return;
    clearAlert();closeResults();$('#keyword').value='';$('#teacher').value='';
    $('main').scrollTop=0;$('#keyword').focus();
    searchHint('已保留 '+targets.length+' 个目标。输入下一门课，栏目可切换。');
    status('已保留现有队列，搜索下一门课即可。','继续加课');
  };
  const pendingTargets=()=>targets.filter(t=>!t.done&&!t.review);
  function settings(preview,automatic){
    if(!targets.length)throw Error('请先搜索并添加目标班级。');
    const seconds=$('#seconds').valueAsNumber;
    if(!Number.isSafeInteger(seconds)||seconds<1||seconds>2147483)throw Error('查询间隔请填写正整数秒。');
    const date=$('#date'), start=preview||!date.value?Date.now():new Date(date.value).getTime();
    if(!preview&&(!date.validity.valid||!Number.isFinite(start)||start<Date.now()-60000))throw Error('请填写有效时间，或清空时间立即开始。');
    if(!pendingTargets().length)throw Error('已无待查目标。请核对结果后移除或重新添加。');
    if(automatic&&pendingTargets().some(t=>targets.some(x=>x!==t&&x.code===t.code&&(x.review||x.done))))
      throw Error('同编号已有已选或待核对的班级，请先核对学校结果并移除旧目标。');
    return {seconds,start};
  }
  $('#batch').onclick=()=>{
    if(active||reviewing)return;
    try{
      const {seconds}=settings(false,true);
      if(targets.some(t=>t.review))throw Error('队列中有待核对项目，请查看学校结果并移除待核对项。');
      const todo=pendingTargets(),groups=[...new Set(todo.map(t=>t.code))];
      const startText=$('#date').value?$('#date').value.replace('T',' ')+' 开始':'立即开始';
      $('#reviewTotal').textContent=groups.length+' 门课 · '+todo.length+' 个待选班级 · '+startText;
      $('#reviewNote').textContent='满员或明确失败时，按 '+seconds+' 秒间隔复查。条件不符或结果不明时暂停。学校弹窗请手动确认。';
      clearAlert();closeResults();reviewing=true;display();queue.scrollTop=0;$('main').scrollTop=0;
      $('#backEdit').focus({preventScroll:true});
    }catch(e){status(e.message,'请检查');$('output').scrollIntoView({block:'nearest'})}
  };
  $('#backEdit').onclick=()=>{
    if(active||!reviewing)return;
    reviewing=false;display();showQueue();status('继续编辑队列，未提交。','已返回');
  };
  $('#batchYes').onclick=()=>{
    if(!reviewing||active)return;
    reviewing=false;display();start(false,true);
  };
  $('#pause').onclick=()=>$('#stop').click();
  function focusTarget(run,t){
    run.focus=t;
    const i=targets.indexOf(t);
    const title=run.preview?'预览':run.batch?'顺序选课':run.auto?'自动选课':'提醒监控';
    $('#progress').textContent=title+' · 第 '+(i+1)+' / '+targets.length+' 项';
    display();queue.children[i]?.scrollIntoView({block:'nearest'});
  }
  function describeRun(run){
    if(run.search)return;
    const h=run.preview?'只查一轮，未提交':run.batch?'按序确认上一门后再继续':run.auto?'自动选课已开启':'仅提醒模式';
    $('#progress').textContent=h;note(h);
    $('main').scrollTop=0;queue.scrollTop=0;
  }
  function display(){
    $('#count').textContent=targets.length+' 个目标';
    const live=!!active&&!active.search;
    const editable=!active&&!reviewing;
    $('#review').hidden=!reviewing;
    $('main').dataset.review=reviewing?'yes':'no';
    $('#settings').hidden=live||reviewing;
    $('#how').hidden=live||reviewing;
    $('#running').hidden=!live;
    $('#manage').hidden=reviewing||live;
    $('#more').disabled=!editable;
    $('#queueActions').hidden=!targets.length||!editable;
    $('#batch').disabled=!editable||!targets.some(t=>!t.done&&!t.review);
    $('#toQueue').hidden=!targets.length||!editable;
    $('#toQueue').textContent='队列 '+targets.length;
    $('output').hidden=reviewing;
    if(reviewing)summary.textContent='海大选课助手 · 等待确认';
    $('#events').hidden=reviewing;
    updateMode();
    $('#clear').disabled=!targets.length||!!active;
    for(const id of ['pick','preview','run','auto','date','seconds'])$('#'+id).disabled=!!active;
    $('#stop').disabled=!active;
    for(const id of ['keyword','teacher','scope','search'])$('#'+id).disabled=!!active;
    $('#cancelSearch').hidden=!active?.search;
    $('#lookup').hidden=live||reviewing;
    targetButtons();
    queue.replaceChildren();
    targets.forEach((t,i)=>{
      const card=node('article','');card.dataset.tone=t.tone;
      card.dataset.current=active?.focus===t?'yes':'no';
      const line=node('div','');line.className='line';
      const tools=node('div','');
      const up=node('button','↑'),down=node('button','↓'),del=node('button','移除');
      up.title='上移';down.title='下移';
      up.setAttribute('aria-label','上移第 '+(i+1)+' 项');down.setAttribute('aria-label','下移第 '+(i+1)+' 项');
      up.disabled=!editable||i===0;down.disabled=!editable||i===targets.length-1;del.disabled=!editable;
      up.onclick=()=>moveTarget(t,-1);down.onclick=()=>moveTarget(t,1);
      del.onclick=()=>{if(!active&&!reviewing){
        targets.splice(i,1);if(!targets.length)$('#auto').checked=false;
        display();status('已移除助手内的目标，校方选课不受影响。','待机')
      }};
      tools.append(up,down,del);line.append(node('strong',(i+1)+'. '+t.label),tools);
      card.append(line,node('small',[tabs.get(t.kind),t.code,t.detail].filter(Boolean).join(' · ')),
        node('small',t.state+(t.attempts?' · 已尝试 '+t.attempts+' 次':'')));
      queue.append(card);
    });
  }
  function update(t,state,tone=''){
    t.state=state+' · '+clock();t.tone=tone;display();
  }
  function add(r){
    if(active||reviewing)return;
    if(!r.tr.isConnected||!docs(root).includes(r.d)||busy(r.d))throw Error('学校列表已切换，请重新搜索。');
    const now=read(r.d).filter(x=>same(r,x));
    if(now.length!==1)throw Error('未能唯一匹配，请重新查询后添加。');
    if(now[0].chosen)throw Error('这个班已选，无需加入监控。');
    if(targets.some(t=>same(t,r)))throw Error('这个班已在队列中。');
    const {code,teacher,kind,identity,ref,label,detail,state,tone,name}=now[0];
    targets.push({code,teacher,kind,identity,ref,label,detail,name,state,tone,attempts:0,done:false});
    if(!searchPage)closeResults();
    display();queue.scrollTop=queue.scrollHeight;
    if(searchPage)searchHint('已加入 '+label+' · 可继续添加其他班级。');
    status('已加入 '+label+'。可继续加课，或点「按顺序选课」核对后提交。','待机');
  }
  function showChoices(rows,source=null){
    closeResults(false);
    searchPage=source;
    $('#browse').hidden=false;
    for(const r of rows){
      const b=node('button','');
      b.dataset.tone=r.tone;b.rowData=r;
      const tag=node('span','');tag.className='add';
      b.append(tag,node('b',r.label),node('small',[r.code,r.detail].filter(Boolean).join(' · ')),node('small',r.state));
      b.onclick=()=>{
        try{add(r)}
        catch(e){closeResults(false);searchHint(e.message,true);status(e.message,'需检查')}
      };
      items.append(b);
    }
    targetButtons();items.scrollTop=0;
    for(const [id,selector] of [['backPage','#dataView_previous'],['nextPage','#dataView_next']]){
      const btn=$('#'+id);
      btn.hidden=!source;
      btn.disabled=!source||!enabled(source.d.querySelector(selector))||(id==='backPage'&&source.page<=1);
    }
  }
  function browsePage(d,kind,word,teacher){
    const rows=read(d);
    if(!rows.length){
      closeResults(false);
      const message=tabs.get(kind)+' · 未查到课程。请检查名称、教师或切换栏目，并检查校方筛选条件。';
      searchHint(message,true);status('没有匹配的班级，已保留监控列表。','无结果');return;
    }
    const page=pageNumber(d);
    const count=text(d.querySelector('#dataView_info')).match(/共\s*([\d,]+)\s*(?:项|条)/)?.[1];
    const title=tabs.get(kind)+' · 第 '+page+' 页 · '+(count?'共 '+count+' 条':'本页 '+rows.length+' 条');
    showChoices(rows,{d,kind,word,teacher,page});
    searchHint(title+' · 可直接加入多个班级');
    status('点击结果只添加到监控列表，不会提交选课。','搜索结果');
    $('main').scrollTop=0;
  }
  function checkSearchValues(d,word,teacher){
    const fields=searchFields(d);
    if(norm(fields.code.value)!==word||norm(fields.teacher?.value)!==teacher)
      throw Error('学校查询条件已改变，请重新搜索。');
  }
  async function findClasses(direction=0){
    if(active||reviewing)return;
    const prior=searchPage;
    const word=norm($('#keyword').value), teacher=norm($('#teacher').value);
    if(!word&&!teacher){
      closeResults(false);searchHint('请输入课程名称、编号或教师。',true);$('#keyword').focus();return;
    }
    const kind=$('#scope').value||getKind(classDocs()[0]||root);
    const chosen=tabs.has(kind)?kind:'getBxxkxx';
    const run={controller:new AbortController(),page:location.href,bound:new WeakSet(),interval:1000,
      next:0,search:true,auto:false,preview:true,actions:0,phase:'搜索中'};
    clearAlert();closeResults(false);active=run;display();
    searchHint('正在查询'+tabs.get(chosen)+'…');
    try{
      for(const d of uniqueDocs())guard(run,d);
      let d,button;
      if(direction){
        if(!prior||prior.kind!==chosen||prior.word!==word||prior.teacher!==teacher)
          throw Error('筛选条件已改变，请重新搜索。');
        d=prior.d;ensureList(run,d);
        if(prior.page!==pageNumber(d))throw Error('学校页码已切换，请重新搜索。');
        checkSearchValues(d,word,teacher);
        button=d.querySelector(direction>0?'#dataView_next':'#dataView_previous');
        if(!enabled(button))throw Error('已经到达分页边界。');
      }else{
        d=await switchTo(run,{kind:chosen});
        await pace(run,'正在搜索'+tabs.get(chosen));ensureList(run,d);
        const fields=searchFields(d);
        if(teacher&&!fields.teacher)throw Error('该栏目没有教师筛选框，请清空教师再试。');
        setField(fields.code,word);setField(fields.teacher,teacher);
        button=fields.button;
      }
      if(!await redraw(run,d,button,'课程搜索'))throw Error('学校暂时繁忙，请稍后搜索。');
      ensureList(run,d);checkSearchValues(d,word,teacher);
      if(direction&&pageNumber(d)!==prior.page+direction)throw Error('未能进入目标页，请重新搜索。');
      // A visible page change is mandatory. Do not reuse previously captured rows.
      finish('搜索完成。','搜索结果');
      browsePage(d,chosen,word,teacher);
    }catch(e){
      if(e===aborted||active&&active!==run)return;
      if(active===run)finish(e.message,'需检查');
      else status(e.message,'需检查');
      closeResults(false);searchHint(e.message,true);
    }
  }
  $('#search').onclick=()=>findClasses();
  $('#cancelSearch').onclick=()=>{if(active?.search)finish('已取消搜索，已保留监控列表。','待机')};
  $('#nextPage').onclick=()=>findClasses(1);
  $('#backPage').onclick=()=>findClasses(-1);
  $('#hideResults').onclick=()=>{if(!active){closeResults();status('已收起搜索结果。','待机')}};
  for(const field of [$('#keyword'),$('#teacher'),$('#scope')]){
    field.addEventListener('input',()=>{if(!active)closeResults()});
    if(field!==$('#scope'))field.addEventListener('keydown',e=>{
      if(e.key==='Enter'&&!e.isComposing&&e.keyCode!==229){
        e.preventDefault();e.stopPropagation();findClasses();
      }
    });
  }
  $('#pick').onclick=()=>{
    if(active||reviewing)return;
    clearAlert();
    if(items.childElementCount&&!searchPage){closeResults();status('已收起候选列表。','待机');return}
    try{
      const d=current(),rows=read(d);
      if(!rows.length)throw Error('当前列表没有课程。可直接输入名称、编号或教师搜索。');
      const ready=rows.filter(r=>r.ready).length,clashes=rows.filter(r=>r.conflict).length;
      const hint='本页 '+rows.length+' 个班 · 可选 '+ready+' · 冲突 '+clashes;
      showChoices(rows);
      searchHint(hint);status(hint+'。点班级只加入队列。','选择班级');
    }catch(e){closeResults(false);searchHint(e.message,true);status(e.message,'待机')}
  };

  $('#clear').onclick=()=>{
    if(active||reviewing)return;
    targets.length=0;closeResults();$('#events').replaceChildren();clearAlert();
    $('#auto').checked=false;display();status('助手队列已清空。','待机');
  };
  const modals='.ui-dialog,.art-dialog,.aui_dialog,.jbox,.layui-layer-tips,dialog[open],[aria-modal=true],.layui-layer-dialog,.layui-layer-iframe,.layui-layer-page,.layui-layer-msg,.sweet-alert,.messager-window';
  const messages='.ui-dialog-content,.aui_content,.jbox-content,.layui-layer-content,.layui-layer-msg,[role=alert]:not(tbody),[role=status]:not(#dataView_info),.toast,.messager-body,.alert,.layui-layer-dialog,.layui-layer-page,dialog[open],.sweet-alert';
  const uniqueDocs=()=>[...new Set([document,...docs(root)])];
  const listOfMessages=()=>uniqueDocs().flatMap(d=>many(d,messages)).filter(e=>!e.closest('table#dataView')&&text(e).length<500);
  const blocked=()=>uniqueDocs().some(d=>many(d,modals).length>0);
  const busy=d=>many(d,'#dataView_processing,.dataTables_processing,[aria-busy=true]').length>0;
  const needsHuman=/安全检查|请勿高频|操作频繁|访问过于频繁|请求频繁|查询过于频繁|请降低频率|验证码|身份验证|重新登录|登录超时|会话过期|请先登录|登录失效|人机验证|安全验证|滑块|登录过期|操作过于频繁|请求过于频繁|访问频繁|访问受限|频率过高|请勿频繁|请勿重复|限制访问/;
  const invalid=/时间冲突|与已选.*冲突|学分.*(超过|上限|超出)|超过.*学分|不符合|不允许|没有权限|无权限|无资格|不在选课时间|选课已结束|已结束选课|禁止选课|不满足|先修课|资格不足/;
  const already=/不能重复选课|重复选择同一课程|已选该门课程|已选此门课程|该门课程已选|本课程已选|已经选修过|已选中该(门)?课程|您已选过|你已选过|已选过该(门)?课|已经选过|已经选了|该课程已选|已选择了该课程|此课程已选/;
  const failed=/选课失败|未选上|未选中该课|未选课成功|选课未成功|提交失败|操作失败|选课不成功|课程已满|容量已满|人数已满|名额已满|已选满|余量不足|容量不足|没有剩余名额|无剩余名额|系统繁忙|服务器繁忙|系统忙[，,！!。]?请/;
  const success=/选课成功|选课操作成功|成功选课|选择课程成功|成功选中|已成功选择|选课已成功|已成功选课|^操作成功[!！。]?$/;
  function classify(s){
    s=clean(s);
    if(!s)return '';
    if(/退课|退选|取消选课|换课|调课|选课成功率|选课成功后|如果|若选课|待审核|等候审核|会话已过期|登录已失效/.test(s))return 'manual';
    if(needsHuman.test(s)||/是否|确定要|请确认|确认选课|正在提交|正在处理|正在选课|处理中|加载中|请稍候/.test(s))return 'manual';
    if(/网络|响应超时|请求超时|未知错误|结果不明|请核实|稍后查看选课结果|请查看选课结果|重复提交|登录|限流|访问限制|取消选课|已取消|请勿重复/.test(s))return 'manual';
    if(invalid.test(s))return 'invalid';
    if(already.test(s)&&!/是否|未选|未曾/.test(s))return 'already';
    if(failed.test(s)&&success.test(s)&&!/未选课成功/.test(s))return 'manual';
    if(failed.test(s))return 'retry';
    if(success.test(s)&&!/失败|未成功|不成功|未选课|退选|退课|选课成功率|选课成功后|如果|若选课|未能|未完成|等待|待审核/.test(s))return 'success';
    return '';
  }
  function finish(message,mode='已停止'){
    const run=active;active=null;
    run?.controller.abort();
    if(run?.search)searchHint(message,mode==='需检查');
    if(run?.pending){
      reviewCourse(run.pending,'结果待核对，核实后移除或重新添加');
    }
    if(mode==='需检查'||mode==='已完成'||mode==='预览完成')$('details').open=true;
    if(run?.auto)$('#auto').checked=false;
    display();status(message,mode);
    if(run&&!run.search&&$('details').open){
      $('output').scrollIntoView({block:'nearest'});
    }
  }
  const aborted=new Error('已停止');
  function check(run){
    if(active!==run||run.controller.signal.aborted)throw aborted;
    if(location.href!==run.page||!docs(document).includes(root))throw Error('选课页面已经切换。');
    if(uniqueDocs().some(d=>/登录/.test(d.title)||many(d,'input[type=password],input[placeholder*="验证码"]').length))
      throw Error('需要登录或完成验证，请手动处理。');
    if(listOfMessages().some(e=>needsHuman.test(clean(text(e)))))throw Error('学校要求验证或限制访问，请手动处理。');
  }
  function wait(run,ms){
    if(active!==run)return Promise.reject(aborted);
    return new Promise((resolve,reject)=>{
      const signal=run.controller.signal;
      const cancel=()=>{clearTimeout(id);reject(aborted)};
      const id=setTimeout(()=>{signal.removeEventListener('abort',cancel);resolve()},Math.max(ms,1));
      signal.addEventListener('abort',cancel,{once:true});
    });
  }
  // The interval is a minimum between actions for the whole tab, including page changes.
  async function pace(run,description){
    check(run);
    while(Date.now()<run.next){
      const left=run.next-Date.now();
      status(description+' · '+Math.ceil(left/1000)+' 秒后继续',run.phase);
      if(run.search)searchHint(description+' · '+Math.ceil(left/1000)+' 秒后继续');
      await wait(run,Math.min(left,1000));check(run);
    }
    if(blocked())throw Error('有弹窗未处理，本轮已停止。');
    status(description,run.phase);
    if(run.search)searchHint(description+'…');
  }
  function sent(run){
    run.next=Date.now()+run.interval;
    run.actions++;
  }
  function guard(run,d){
    if(run.bound.has(d))return;
    run.bound.add(d);
    const manual=e=>{
      if(!e.isTrusted||active!==run||e.composedPath().includes(host))return;
      const element=e.target.closest?.('button,a,span,li,input,select,[role=button]');
      if(!element)return;
      if(e.target.closest(modals))return;
      if(element.matches('input,select')||element.closest('#dataView_paginate')||
        /^(选课|选择|退课|退选|查询|必修选课|选修选课|专业内跨年级选课|选课结果|选课学分情况|安全退出选课|切换选课轮次)$/.test(clean(text(element)))){
        finish('检测到手动操作，已停止轮询。');
      }
    };
    for(const type of ['click','input','change'])d.addEventListener(type,manual,{capture:true,signal:run.controller.signal});
  }
  async function switchTo(run,t){
    check(run);
    const existing=classDocs().filter(d=>getKind(d)===t.kind);
    if(existing.length===1){guard(run,existing[0]);return existing[0]}
    const name=tabs.get(t.kind);
    const links=docs(root).flatMap(d=>many(d,'li')).filter(e=>text(e)===name);
    if(links.length!==1||!enabled(links[0]))throw Error('找不到栏目“'+name+'”，请手动切换。');
    await pace(run,'切换至'+name);
    if(!links[0].isConnected)throw Error('栏目已切换。');
    sent(run);links[0].click();
    const until=Date.now()+25000;
    while(Date.now()<until){
      await wait(run,180);check(run);
      const ds=classDocs().filter(d=>getKind(d)===t.kind&&d.readyState==='complete'&&many(d,'table#dataView').length===1&&!busy(d));
      if(ds.length===1){
        guard(run,ds[0]);
        await wait(run,400);
        return ds[0];
      }
    }
    throw Error('切换栏目超时，请检查当前页面。');
  }
  function pageNumber(d){
    const page=many(d,'#dataView_paginate .paginate_active,#dataView_paginate .current');
    if(page.length===1)return +text(page[0])||1;
    const s=text(d.querySelector('#dataView_info')).match(/显示\s*(\d+)\s*(?:到|至)/);
    return s?Math.max(1,Math.ceil(Number(s[1])/10)):1;
  }
  function setField(input,value){
    if(!input)return;
    if(input.readOnly||!enabled(input))throw Error('课程筛选框不可编辑。');
    if(input.value===value)return;
    input.value=value;
    input.dispatchEvent(new input.ownerDocument.defaultView.Event('input',{bubbles:true}));
    if(input.value!==value)throw Error('页面未接受筛选条件。');
  }
  function ensureList(run,d){
    check(run);
    if(!classDocs().includes(d))throw Error('课程列表已切换，停止以免误选。');
  }
  async function redraw(run,d,button,description){
    ensureList(run,d);
    if(!enabled(button)||!button.isConnected||blocked()||busy(d))throw Error('页面尚未就绪或有弹窗，请检查。');
    const table=grid(d), body=table.tBodies[0];
    let changed=0;
    // Never act on the previous page while an asynchronous search is still in flight.
    const observer=new MutationObserver(records=>{
      if(records.some(m=>m.target.nodeName==='TBODY'||m.target.closest?.('tbody')||
          [...m.addedNodes,...m.removedNodes].some(n=>n.nodeName==='TBODY')))changed=Date.now();
    });
    observer.observe(table,{subtree:true,childList:true,characterData:true});
    const before=new Map(listOfMessages().map(e=>[e,text(e)]));
    try{
      sent(run);button.click();
      const until=Date.now()+25000;
      while(Date.now()<until){
        await wait(run,120);ensureList(run,d);
        const msg=listOfMessages().find(e=>before.get(e)!==text(e)&&classify(text(e))==='retry');
        if(msg&&!blocked())return false;
        if(blocked()&&!busy(d)&&listOfMessages().some(e=>classify(text(e))==='manual'&&!/加载|请稍候|处理中/.test(text(e))))throw Error('查询遇到弹窗，请手动检查。');
        const redrawn=!table.isConnected||(body&&!body.isConnected)||changed;
        if(!redrawn||busy(d)||blocked()||Date.now()-changed<180)continue;
        const fresh=many(d,'table#dataView');
        if(fresh.length!==1)continue;
        const txt=norm(fresh[0].tBodies[0]?.innerText);
        if(!txt||/加载中|正在加载|正在查询|数据处理中|请稍候/.test(txt))continue;
        if(needsHuman.test(txt))throw Error('请处理学校的登录或频率提示。');
        return true;
      }
      throw Error(description+'未收到新表格，已停止，防止用旧余量选课。');
    }finally{observer.disconnect()}
  }
  async function locate(run,t,byCode=false){
    const d=await switchTo(run,t);
    await pace(run,'查询 '+t.label);ensureList(run,d);
    const fields=searchFields(d);
    const teacher=!byCode&&fields.teacher&&!/[,，、;；\n]/.test(t.teacher)?t.teacher:'';
    setField(fields.code,t.code);setField(fields.teacher,teacher);
    if(!await redraw(run,d,fields.button,'精准查询'))return {retry:true};
    let previous=0, restarted=false;
    for(;;){
      ensureList(run,d);
      const page=pageNumber(d);
      if(page<=previous)throw Error('分页没有正常前进，已暂停。');
      checkSearchValues(d,t.code,teacher);
      const rows=read(d);
      const matches=rows.filter(r=>same(t,r));
      if(!matches.length&&rows.some(r=>r.identity===t.identity)){
        throw Error('学校的班级操作标识已变化。请移除该目标并重新搜索，以免选错。');
      }
      if(matches.length>1)throw Error('存在多个相同班级，无法安全区分。');
      if(matches.length===1){
        if(!t.ref&&many(d,'#dataView_paginate a').some(a=>/^\d+$/.test(text(a))&&+text(a)>1))
          throw Error('查询有多页同类结果，缺少唯一班级标识。');
        return {r:matches[0],page};
      }
      if(!restarted&&previous===0&&page>1){
        const first=d.querySelector('#dataView_first');
        await pace(run,'检查筛选结果首页');ensureList(run,d);
        if(!await redraw(run,d,first,'回到首页'))return {retry:true};
        restarted=true;
        if(pageNumber(d)!==1)throw Error('筛选结果无法返回首页。');
        continue;
      }
      const next=d.querySelector('#dataView_next');
      if(!enabled(next)||!rows.length){
        if(teacher){
          note(t.label+' · 教师条件未匹配，改用编号复查原班');
          return locate(run,t,true);
        }
        return {miss:true};
      }
      previous=page;
      await pace(run,'查找 '+t.label+' · 第 '+(page+1)+' 页');ensureList(run,d);
      if(!await redraw(run,d,next,'下一页'))return {retry:true};
    }
  }
  // Mirror short, unequivocal enrollment receipts into the panel during this click only.
  // Prompts, confirmation boxes and authentication challenges always remain with the user.
  function captureReceipt(run,doc,receipts){
    const w=doc.defaultView, prior=w?.alert;
    if(!w||typeof prior!=='function')return ()=>{};
    function notice(...args){
      const msg=typeof args[0]==='string'?norm(args[0]):'';
      const result=classify(msg);
      const plain=msg.length<180&&!/[?？]|确认|验证|请注意|提示您|同意|继续操作|请前往|退选|退课|如果|警告|风险|请阅读|待审核/.test(msg);
      if(active===run&&run.pending&&plain&&['retry','success','already','invalid'].includes(result)&&
         /选课|课程已满|容量已满|名额已满|人数已满|选过该门课程|余量不足/.test(msg)){
        receipts.add(result);
        note('校方提示 · '+msg.slice(0,90));
        return;
      }
      if(result==='manual'&&needsHuman.test(msg))receipts.add('manual');
      return prior.apply(w,args);
    }
    try{w.alert=notice}catch{return ()=>{}}
    const restore=()=>{
      try{if(w.alert===notice)w.alert=prior}catch{}
      run.controller.signal.removeEventListener('abort',restore);
    };
    run.controller.signal.addEventListener('abort',restore,{once:true});
    return restore;
  }
  // Only a new and explicit response to this single outstanding click may drive a retry.
  async function submit(run,t,hit){
    const d=hit.d;
    ensureList(run,d);
    const rows=read(d).filter(r=>same(t,r));
    if(rows.length!==1||!rows[0].ready||rows[0].action!==hit.action||!hit.action.isConnected||blocked()||busy(d))
      throw Error('班级、按钮或页面状态已变化，本次未点击。');
    if(!t.code||!t.name||(!t.ref&&!t.teacher))throw Error('无法确认目标班级，停止提交。');
    if(clean(text(hit.action))!=='选课'||hit.action.closest('tr')!==hit.tr)throw Error('当前按钮不是目标班的选课操作。');
    const before=new Map(listOfMessages().map(e=>[e,text(e)]));
    const receipts=new Set(), observers=[], restore=[];
    function sample(){
      for(const e of listOfMessages()){
        const s=text(e);
        if(!s||before.get(e)===s)continue;
        const type=classify(s);
        if(type&&type!=='manual')receipts.add(type);
        if(needsHuman.test(clean(s))||/网络异常|结果不明|响应超时|请求超时|重复提交/.test(clean(s)))receipts.add('manual');
      }
    }
    for(const domain of uniqueDocs()){
      const obs=new MutationObserver(sample);
      obs.observe(domain.body||domain.documentElement,{childList:true,subtree:true,characterData:true,attributes:true,attributeFilter:['style','class']});
      observers.push(obs);
    }
    try{
      run.pending=t;t.attempts++;
      update(t,'已点击，正在等学校回执');
      status(t.label+' · 等待结果。确认框和验证码请手动处理。','等待回执');
      note(t.label+' · 第 '+t.attempts+' 次点击');
      for(const domain of new Set([d,root,d.defaultView.frameElement?.ownerDocument].filter(Boolean))){
        restore.push(captureReceipt(run,domain,receipts));
      }
      hit.action.scrollIntoView({block:'nearest',inline:'nearest'});
      check(run);
      hit.action.click();
      const until=Date.now()+60000;let slow=false;
      while(Date.now()<until){
        check(run);sample();
        if(receipts.has('manual'))break;
        if(classDocs().includes(d)&&!busy(d)&&many(d,'table#dataView').length===1){
          if(read(d).some(r=>r.identity===t.identity&&r.chosen))receipts.add('success');
        }
        const ok=receipts.has('already')||receipts.has('success');
        if(ok&&(receipts.has('retry')||receipts.has('invalid')))break;
        if(ok){run.pending=null;return receipts.has('success')?'success':'already'}
        if(receipts.has('invalid')){run.pending=null;return 'invalid'}
        if(receipts.has('retry')&&!blocked()){
          run.pending=null;
          run.next=Math.max(run.next,Date.now()+run.interval);
          return 'retry';
        }
        if(!slow&&until-Date.now()<55000){
          slow=true;
          status(t.label+' · 已点学校「选课」，等待确认。未收到结果前不会重发。','等待回执');
        }
        if(blocked()&&!receipts.has('retry')){
          if(uniqueDocs().some(doc=>many(doc,modals).some(e=>!e.matches('.layui-layer-msg,.layui-layer-tips'))))
            $('details').open=false;
          status('请查看学校弹窗。助手不会替你确认或重复提交。','请处理弹窗');
        }
        await wait(run,250);
      }
      throw Error('没有收到明确结果。请在“选课结果”核对后再操作，未自动重发。');
    }finally{for(const undo of restore)undo();for(const obs of observers)obs.disconnect()}
  }
  function reviewCourse(t,reason){
    for(const item of targets.filter(x=>x.code===t.code&&!x.done)){
      item.review=true;
      update(item,item===t?reason:'同课程需核对，暂停备选','bad');
    }
    note(t.label+' · '+reason);
  }
  function complete(t,reason){
    for(const item of targets.filter(x=>x.code===t.code)){
      item.done=true;item.review=false;
      update(item,item===t?reason:'同编号已有结果，停止备选','good');
    }
    note(t.label+' · '+reason);
  }
  function deferBusy(run,t){
    t.errors=(t.errors||0)+1;
    t.retryAt=Date.now()+Math.max(5000,run.interval)*Math.min(2**Math.min(5,t.errors),32);
    update(t,'查询繁忙，稍后重试','bad');
  }
  async function waitForDialog(run){
    if(!blocked())return;
    status('正在等学校关闭提示。如有确认弹窗，请先处理。','等候处理');
    while(blocked()){await wait(run,180);check(run)}
    $('details').open=true;
  }
  function finished(){
    const needsReview=targets.some(t=>t.review&&!t.done);
    finish(needsReview?'剩余目标需要人工核对。':'所有课程均收到成功或已选提示，请核对学校「选课结果」。',needsReview?'需检查':'已完成');
  }
  async function execute(run){
    while(Date.now()<run.start){
      const ms=run.start-Date.now();
      status('倒计时 '+Math.ceil(ms/1000)+' 秒 · '+(run.auto?'自动选课':'仅提醒'),'定时等待');
      await wait(run,Math.min(ms,1000));check(run);
    }
    let round=0;
    for(;;){
      check(run);
      const todo=pendingTargets();
      if(!todo.length){finished();return}
      const plan=run.batch?todo.filter(t=>t.code===todo[0].code):todo;
      round++;
      run.phase=run.preview?'只查一轮':run.batch?'顺序选课':'第 '+round+' 轮';
      let advanced=false;
      for(const t of plan){
        if(t.done||t.review||t.retryAt>Date.now())continue;
        focusTarget(run,t);
        const result=await locate(run,t);
        check(run);
        if(result.retry){deferBusy(run,t);continue}
        t.errors=0;t.retryAt=0;
        if(result.miss){
          update(t,'本次未找到，未提交','bad');
          note(t.label+' · 未匹配到原班，请核对名称、教师和校方筛选条件。');continue;
        }
        const r=result.r;
        const line=r.state+' · 搜索结果第 '+result.page+' 页';
        update(t,line,r.tone);
        note(t.label+' · '+r.state);
        if(run.preview)continue;
        if(r.chosen){
          complete(t,'页面显示已选');advanced=true;
          if(run.batch)break;
          continue;
        }
        if(!r.ready){
          const why=t.label+' · '+r.state+'，本轮未提交。';
          status(why,run.phase);
          if(run.batch&&(r.conflict||/余量不明|暂不可选/.test(r.state))){
            if(!plan.some(alt=>alt!==t&&!alt.done&&!alt.review&&plan.indexOf(alt)>plan.indexOf(t))){
              finish(why+'请在教务系统核对后再继续。','需检查');return;
            }
          }
          continue;
        }
        if(!run.auto){
          alertRow(r);
          finish('发现余量，未自动提交。点「按顺序选课」核对并选课，或启用自动选课。','有余量');
          return;
        }
        const outcome=await submit(run,t,r);
        check(run);
        if(outcome==='retry'){
          update(t,'校方明确返回失败，下轮重试','bad');
          note(t.label+' · 明确失败，将先复查目标班');
        }else if(outcome==='invalid'){
          t.review=true;update(t,'条件不符，需核对选课规则','bad');
        }else if(outcome==='already'){
          reviewCourse(t,'学校提示已选过，请核对具体班级');
        }else{
          complete(t,'学校返回选课成功');advanced=true;
        }
        if(run.batch&&t.review){finish('当前课需要人工核对，未提交下一门。','需检查');return}
        await waitForDialog(run);
        if(run.batch&&advanced)break;
      }
      if(run.preview){
        finish('只查一轮已结束，共 '+targets.length+' 个目标。未提交选课。','预览完成');return;
      }
      if(!pendingTargets().length){finished();return}
      // The next *different* course can start immediately after a confirmed result.
      // Never accelerate retries, busy responses, or requests for the current class.
      if(run.batch&&advanced){run.next=0;continue}
      const remaining=run.batch?plan.filter(t=>!t.done&&!t.review):pendingTargets();
      const earliest=Math.min(...remaining.map(t=>t.retryAt||0));
      while(remaining.length&&Date.now()<earliest){
        status('查询繁忙，正在退避等待。','稍后重试');
        await wait(run,Math.min(earliest-Date.now(),1000));check(run);
      }
      await wait(run,50);
    }
  }
  function start(preview,batch=false){
    if(active||reviewing)return;
    clearAlert();closeResults();
    try{
      const auto=!preview&&(batch||$('#auto').checked);
      const {seconds,start}=settings(preview,auto);
      for(const t of targets){t.errors=0;t.retryAt=0}
      const run={controller:new AbortController(),page:location.href,bound:new WeakSet(),interval:seconds*1000,
        preview,batch,auto,next:0,start,actions:0,phase:'准备查询'};
      active=run;display();
      for(const d of uniqueDocs())guard(run,d);
      describeRun(run);
      async function launch(){
        if(!run.auto||!navigator.locks)return execute(run);
        return navigator.locks.request('haida-course-selection-active',{ifAvailable:true},lock=>{
          if(active!==run)return;
          if(!lock)throw Error('另一个选课标签正在自动运行，请先停止那个任务。');
          return execute(run);
        });
      }
      launch().catch(e=>{
        if(active!==run||e===aborted)return;
        finish('已停止 · '+e.message+(run.pending?' 请先核对选课结果。':''),'需检查');
      });
    }catch(e){status(e.message,'请检查');$('output').scrollIntoView({block:'nearest'})}
  }
  $('#preview').onclick=()=>start(true);
  $('#run').onclick=()=>start(false);
  $('#stop').onclick=()=>{clearAlert();finish(active?.pending?'已停止。已发出的选课请求无法撤回，请核对结果。':'已停止，保留队列。')};
  const leave=()=>{clearAlert();if(active)finish('已离开选课页面')};
  window.addEventListener('pagehide',leave);
  display();
  return ()=>{leave();window.removeEventListener('pagehide',leave);host.remove()};
 }
})();
