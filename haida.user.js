// ==UserScript==
// @name         海大选课助手
// @namespace    local.hainanu.course
// @version      1.2.0
// @description  当前页教学班定时选择、余量观察与可选查询
// @match        https://jxgl.hainanu.edu.cn/jsxsd/*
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
     请进入「培养管理 → 选课管理 → 学生选课中心」，选择批次并进入选课。打开课程列表后，点「从课表添加」。若另开窗口，请在新窗口操作。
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
 host.style.cssText='position:fixed;right:12px;top:42px;z-index:2147483646';
 document.body.append(host);
 const ui=host.attachShadow({mode:'open'});
 ui.innerHTML=`<style>
 details{width:min(332px,94vw);background:white;color:#183347;font:14px/1.6 system-ui;border-radius:12px;box-shadow:0 4px 24px #1234}
 details:not([open]){width:auto}summary{cursor:pointer;background:#095e62;color:white;padding:9px 14px;border-radius:10px}
 section{padding:12px;max-height:calc(100vh - 146px);overflow:auto}input:not([type=checkbox]),textarea{box-sizing:border-box;width:100%;padding:6px;border:1px solid #aac;border-radius:5px}
 button{background:#095e62;color:white;border:none;padding:7px 12px;border-radius:6px;cursor:pointer;margin:6px 2px}button#stop{background:#914433}
 output{display:block;white-space:pre-wrap;overflow-wrap:anywhere;background:#eff6f6;padding:7px}label{display:block}
 #items button{display:block;width:100%;background:#edf6f5;color:#154a4b;text-align:left;margin:4px 0;overflow-wrap:anywhere}
 #items{max-height:180px;overflow:auto} #pick{background:#e5f3f3;color:#0c5e63}
 summary{font-weight:600}small{display:block;color:#496577;margin-bottom:6px}
 input{accent-color:#095e62}textarea{resize:vertical}button:hover{filter:brightness(.92)}
 </style><details open><summary>海大选课助手 · 点击收起</summary><section>
 <button id="pick">从课表添加</button> 按优先级每行一个班
 <div id="items"></div>
 <textarea rows="3" placeholder="课程名 | 教师 | 班号&#10;每项须与表格单元格完全一致"></textarea>
 <label>开始时间（本机时间，留空立即）<input type="datetime-local" step="1"></label>
 <label><input type="checkbox" id="query">每 60 秒点一次唯一的“查询”</label>
 <label><input type="checkbox" id="auto">自动点击一次“选课”（可能直接选中）</label>
 <button id="preview">预览</button><button id="run">开始</button><button id="stop">停止</button>
 <small>仅当前页 · 最长 30 分钟 · 请保持前台<br>验证码及确认需手动处理。未勾查询时不刷新余量。<br>未找到余量列时，按按钮是否可用判断。</small>
 <output aria-live="polite">请先查出目标课程。仅看当前页，运行最多 30 分钟。确认弹窗需手动处理。</output>
 </section></details>`;
 const get=s=>ui.querySelector(s), show=s=>get('output').textContent=s;
 const norm=s=>s.trim().replace(/\s+/g,' ');
 const controls=e=>Array.from(e.querySelectorAll('a,button,input[type=button],input[type=submit],[role=button]')).filter(visible);
 const label=e=>norm(e.innerText||e.value||e.getAttribute('aria-label')||e.title||'');
 const enabled=e=>!e.matches(':disabled,[aria-disabled=true],.disabled')&&!e.closest('.disabled,[inert]')&&e.ownerDocument.defaultView.getComputedStyle(e).pointerEvents!=='none';
 const clean=s=>s.replace(/\s+/g,'');
 const spare=/^(余量|剩余人数|剩余容量|可选人数|剩余名额|剩余|可选余量|剩余量|剩余可选人数|余量\(人\))$/;
 const capacity=/^(容量|限选人数|课容量|计划人数|人数上限|教学班容量|最大人数)$/;
 const taken=/^(已选|已选人数|实选人数|选课人数)$/;
 const identity=/课程名|课程号|课程代码|课程编号|教学班|班号|课序号|教师|老师|上课时间|上课地点|开课校区|授课时间|授课地点/;
 const changing=/^(操作|序号|状态|选课状态|备注|选课|序列号|选择|选课操作)$/;
 const action=/^(选课|选择|选修)$/;
 function readRows(){
   if(!docs(document).includes(root))throw Error('选课中心已切换，请重新打开');
   const rows=[];
   for(const doc of docs(root)){
     if(/登录/.test(doc.title)||doc.querySelector('input[type=password]')&&visible(doc.querySelector('input[type=password]')))throw Error('请先在教务系统登录');
     for(const table of doc.querySelectorAll('table')){
       if(!visible(table))continue;
       const first=table.rows[0];
       const head=table.tHead?.rows[table.tHead.rows.length-1]||
         (first&&Array.from(first.cells).some(c=>c.tagName==='TH'||/^(课程名称|课程名|课程编号|教学班号|课程代码)$/.test(clean(c.textContent)))?first:null);
       const names=Array.from(head?.cells||[],c=>clean(c.textContent));
       for(const row of table.rows){
         if(row===head||row.closest('thead,tfoot')||!visible(row)||row.cells.length<2||row.querySelector('table'))continue;
         const cells=Array.from(row.cells,c=>visible(c)?norm(c.innerText):'');
         const buttons=controls(row).filter(b=>action.test(clean(label(b))));
         const stable=cells.filter((v,i)=>v&&!/[|｜]/.test(v)&&identity.test(names[i]||'')&&!/人数|容量|余量/.test(names[i]));
         const fallback=cells.filter((v,i)=>v&&!/[|｜]/.test(v)&&!action.test(clean(v))&&!/^(已满|已选|退选|未开放|不可选|\d+)$/.test(v)
           &&![changing,spare,capacity,taken].some(re=>re.test(names[i])));
         const keys=[...new Set(stable.length>=2?stable:[...stable,...fallback])];
         const num=re=>{
           const i=names.findIndex(n=>re.test(n));
           if(i<0)return null;
           return /^\d+\s*人?$/.test(cells[i])?parseInt(cells[i],10):NaN;
         };
         let left=num(spare);
         const max=num(capacity), used=num(taken);
         if(left===null&&max!==null&&used!==null)left=max-used;
         const blocked=cells.some(v=>/已满|满员|已选中|不可选|已选课|未开放|未开始|冲突|^已选$|^退选$|^退课$/.test(v.replace(/无冲突|不冲突/g,'')));
         const button=buttons[0];
         const ready=buttons.length===1&&enabled(button)&&!blocked&&(left===null||left>0);
         const remaining=left===null?'未找到余量列':Number.isNaN(left)?'余量格式未知':'余量 '+left;
         const desc=cells.filter(Boolean).join(' · ');
         const state=ready?'可点击':buttons.length!==1?'未找到唯一选课按钮':'等待';
         rows.push({doc,row,button,keys,cells,desc,ready,info:state+' · '+remaining+'\n'+desc});
       }
     }
   }
   return rows;
 }
 const area=get('textarea'), items=get('#items'), summary=get('summary');
 function selected(){
   const targets=area.value.split(/\r?\n/).filter(l=>l.trim()).map(l=>l.split(/[|｜]/).map(norm));
   if(!targets.length||targets.some(t=>t.some(p=>!p)))throw Error('请从课表添加，或填写课程与班号');
   return targets;
 }
 function scan(targets){
   const rows=readRows();
   const list=targets.map(parts=>{
     const matches=rows.filter(r=>parts.every(p=>r.cells.includes(p)));
     if(matches.length!==1)throw Error(parts.join(' / ')+' 匹配 '+matches.length+' 行，请核对当前页和班号');
     return matches[0];
   });
   if(new Set(list).size!==list.length)throw Error('多个目标指向同一行');
   if(list.some(x=>x.doc!==list[0].doc))throw Error('请只在同一张课表内选择');
   return list;
 }
 let timer,flash,oldTitle,detach;
 function stop(msg,mode='已停止'){
   clearTimeout(timer); timer=null;
   detach?.();detach=null;
   summary.textContent='海大选课助手 · '+mode;
   show(msg);
 }
 function clearAlert(){
   if(flash)flash.cancel();
   if(oldTitle!==undefined&&document.title.startsWith('【选课提醒】'))document.title=oldTitle;
   oldTitle=undefined;
 }
 get('#pick').onclick=()=>{
   clearAlert(); stop('请在列表中添加目标，不会提交选课。','选班');
   if(items.childElementCount){items.replaceChildren();show('已收起候选列表');return}
   try{
     const options=readRows().filter(r=>r.keys.length&&(r.button||r.cells.some(c=>/^(已满|满员|未开放)$/.test(c))));
     if(!options.length)throw Error('当前页没找到选课行，请打开课程列表，也可手填并预览。');
     for(const r of options){
       const b=document.createElement('button');
       b.type='button'; b.textContent='＋ '+r.desc;
       b.onclick=()=>{
         const key=r.keys.join(' | ');
         if(!area.value.split('\n').includes(key))area.value=[area.value.trim(),key].filter(Boolean).join('\n');
         items.replaceChildren(); run(true);
       };
       items.append(b);
     }
   }catch(e){stop(e.message)}
 };
 function run(preview){
   clearAlert();items.replaceChildren();stop('检查中');
   try{
     const targets=selected(), date=get('[type=datetime-local]');
     if(!preview&&!date.validity.valid)throw Error('请检查时间');
     const startAt=preview||!date.value?Date.now():new Date(date.value).getTime();
     if(!Number.isFinite(startAt))throw Error('请检查时间');
     const until=Math.max(startAt,Date.now())+1800000;
     const auto=get('#auto').checked, query=get('#query').checked;
     const first=scan(targets), doc=first[0].doc, url=location.href, frameUrl=doc.URL;
     const describe=list=>list.map((r,i)=>(i+1)+'. '+r.info).join('\n\n');
     if(preview)return stop(describe(first),'预览');
     const fingerprint=list=>JSON.stringify(list.map(r=>r.keys));
     const expected=fingerprint(first);
     let nextQuery=0, waitingUntil=0;
     // Manual activity takes precedence over a pending timer.
     const manual=e=>{
       const b=e.target.closest?.('button,a,input,[role=button]');
       if(e.isTrusted&&b&&/^(选课|选择|选修|退选|退课)$/.test(clean(label(b))))stop('检测到手动操作，已停止');
     };
     doc.addEventListener('click',manual,true);
     detach=()=>doc.removeEventListener('click',manual,true);
     function tick(){
       try{
         const now=Date.now();
         if(location.href!==url||doc.URL!==frameUrl)throw Error('页面已切换');
         if(now>=until)throw Error('已到 30 分钟上限');
         if(now<startAt){
           const seconds=Math.ceil((startAt-now)/1000);
           summary.textContent='海大选课助手 · '+seconds+' 秒';
           show('定时等待 · '+(auto?'自动点击一次':'只提醒')+'\n'+describe(first));
           timer=setTimeout(tick,Math.min(1000,startAt-now));return;
         }
         const dialog='dialog[open],[aria-modal=true],.layui-layer-dialog,.layui-layer-iframe';
         if([document,root,doc].some(d=>Array.from(d.querySelectorAll(dialog)).some(visible)))throw Error('请先处理页面弹窗');
         let list;
         try{list=scan(targets)}
         catch(e){
           if(now<waitingUntil&&e.message.includes('匹配 0 行')){timer=setTimeout(tick,500);return}
           throw e;
         }
         if(list[0].doc!==doc||fingerprint(list)!==expected)throw Error('教学班信息或页面已变，请重新预览');
         const hit=list.find(r=>r.ready);
         if(hit){
           stop((auto?'准备点击':'发现可点击按钮，请手动选课')+'\n'+hit.info,'请查看');
           get('details').open=true;
           hit.row.scrollIntoView({block:'center'});
           flash=hit.row.animate?.([{outline:'3px solid #f1a61d'},{outline:'3px solid transparent'}],{duration:1400,iterations:6});
           oldTitle=document.title;document.title='【选课提醒】'+oldTitle;
           if(auto){
             if(!hit.button.isConnected||!enabled(hit.button)||!visible(hit.button))throw Error('按钮已变化，请重新预览');
             hit.button.click();
             show('已点一次，已停止。请处理弹窗并核对选课结果。\n'+hit.info);
           }
           return;
         }
         summary.textContent='海大选课助手 · 观察中';
         show((query?'定时查询':'只读当前页')+' · '+new Date().toLocaleTimeString()+'\n'+describe(list));
         if(query&&now>=nextQuery){
           const q=controls(doc).filter(b=>clean(label(b))==='查询'&&enabled(b));
           if(q.length!==1)throw Error('无法唯一确定查询按钮');
           nextQuery=now+60000;waitingUntil=now+15000;
           q[0].click();timer=setTimeout(tick,1500);return;
         }
         timer=setTimeout(tick,1000);
       }catch(e){stop('已停止 · '+e.message)}
     }
     tick();
   }catch(e){stop('已停止 · '+e.message)}
 }
 get('#preview').onclick=()=>run(true);
 get('#run').onclick=()=>run(false);
 get('#stop').onclick=()=>{clearAlert();stop('已停止')};
 ui.addEventListener('input',()=>{clearAlert();stop('设置已变化，请重新预览并开始')});
 const leave=()=>{clearAlert();stop('已离开页面')};
 window.addEventListener('pagehide',leave);
 return ()=>{leave();window.removeEventListener('pagehide',leave);host.remove()};
 }
})();
