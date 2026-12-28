'use strict';
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)]
const paths={
 menu:'M3 6h18M3 12h18M3 18h18', search:'M17 17l4 4 M19 10.7a8.3 8.3 0 1 1-16.6 0 8.3 8.3 0 1 1 16.6 0',
 book:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14', lab:'M9 3h6m-5 0v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8',
 note:'M18 3H5v18h14V3zM3 8h4M3 15h4m4-7h5m-5 4h5m-5 4h3', moon:'M20.8 13A9 9 0 1 1 11 3a7 7 0 0 0 9.8 10Z',
 sun:'M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0M12 1v2m0 18v2M1 12h2m18 0h2M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2',
 right:'m9 6 6 6-6 6',down:'m6 9 6 6 6-6',left:'m15 6-6 6 6 6',arrow:'M4 12h16m-6-6 6 6-6 6',
 save:'M6 4q0-1 1-1h10q1 0 1 1v17l-6-4-6 4z',play:'M8 5v14l11-7z',check:'m4 12 5 5L20 6',
 monitor:'M3 4h18v13H3zM12 17v4m-4 0h8M10 8v5l4-2.5z',
 copy:'M9 9h11v12H9zM5 15H3V3h11v2', expand:'M3 9V3h6m6 0h6v6M3 15v6h6m6 0h6v-6',
 reset:'M3 11a9 9 0 1 1 2 7M3 5v6h6',close:'M6 6l12 12M6 18 18 6', code:'m7 7-5 5 5 5m10-10 5 5-5 5M14 4l-4 16',
 map:'M9 3h6v5H9zM3 16h6v5H3zm12 0h6v5h-6zM12 8v4m-6 4v-4h12v4',
 quiz:'M9 5H5v16h14V5h-4M9 3h6v4H9zm0 11 2 2 4-5',
 bulb:'M9 17q0-2-2-4a7 7 0 1 1 10 0q-2 2-2 4zM10 21h4',download:'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5',
 layers:'m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',minus:'M5 12h14',plus:'M5 12h14M12 5v14',edit:'M13 5H4v15h15v-9M10 14l4-1 8-8-3-3-8 8z',
}
const I=(n,w=18)=>'<svg aria-hidden="true" width="'+w+'" height="'+w+'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8"><path d="'+paths[n]+'"/></svg>'
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;')
const ids=Object.keys(lessons),books={c:'Rust 實戰筆記',s:'三語語法對照',m:'Harbor 專案實作'}
const num=k=>k.slice(1).padStart(2,'0'), title=k=>k==='c2'?'所有權與移動':lessons[k].name.split('｜')[0]
const groups={c:{0:'準備環境',1:'語言基礎',10:'並行與資料處理',15:'庫存訂單系統',27:'測試與建置',32:'跨語言移植',42:'進階實作'},s:{1:'變數與流程',13:'字串與集合',33:'函式與型別',43:'檔案、並行與測試'},m:{1:'模組與交易',5:'庫存與訂單',8:'執行環境與服務',11:'遷移與稽核'}}
const icons={demo:'monitor',read:'book',map:'map',quiz:'quiz',src:'code',errors:'bulb',compare:'layers'}
const labels={demo:'互動演示',read:'課程講義',map:'架構與流程',quiz:'隨堂練習',src:'逐行讀碼',compare:'三語對照',py:'Python',go:'Go',rs:'Rust',errors:'除錯'}
const key='harbor-study-v1'
const fields=['done','fav','notes','wrong']
let persistent=true
function readState(){
 let obj
 try{obj=JSON.parse(localStorage.getItem(key))}catch{obj=null}
 const out={dark:obj?.dark===true,last:ids.includes(obj?.last)?obj.last:'c2'}
 for(const f of fields){
  out[f]={}
  for(const k of ids){
   const v=obj?.[f]?.[k]
   if(f==='notes'?typeof v==='string'&&v.length>0&&v.length<=12000:v===1||v===true)out[f][k]=v
  }
 }
 return out
}
let state=readState(),baseline=structuredClone(state),current=state.last,tab,mode,step=0,book=current[0],timer,zoom=1
function toast(t){$('#msg').textContent=t;clearTimeout(timer);timer=setTimeout(()=>$('#msg').textContent='',3200)}
function save(){
 const fresh=readState()
 for(const f of fields)for(const k of ids){
  if(state[f][k]===baseline[f][k])continue
  if(state[f][k])fresh[f][k]=state[f][k]
  else delete fresh[f][k]
 }
 for(const k of ids){
  if(state.done[k]!==baseline.done[k]||state.wrong[k]!==baseline.wrong[k]){
   if(state.done[k])delete fresh.wrong[k]
   if(state.wrong[k])delete fresh.done[k]
  }
 }
 for(const f of ['last','dark'])if(state[f]!==baseline[f])fresh[f]=state[f]
 try{
  localStorage.setItem(key,JSON.stringify(fresh))
  state=fresh;baseline=structuredClone(state);persistent=true
 }catch{persistent=false;toast('無法寫入瀏覽器，目前只保留在本頁。')}
}
window.addEventListener('storage',e=>{
 if(e.key!==key||!persistent)return
 state=readState();baseline=structuredClone(state)
 if(document.documentElement.classList.contains('dark')!==state.dark){
  document.documentElement.classList.toggle('dark',state.dark)
  const toggle=$('[data-a=theme]')
  toggle.innerHTML=I(state.dark?'sun':'moon',19)
  toggle.title=state.dark?'切換淺色':'切換深色'
  toggle.setAttribute('aria-label',toggle.title)
 }
 if(mode==='notes')notebook()
 if(mode==='lesson'){
  if(tab==='quiz'){
   $('.quiz .over').textContent=state.done[current]?'已答對 · 可再練習':state.wrong[current]?'待複習':'單選題'
  }
  const btn=$('[data-a=favorite]')
  btn.setAttribute('aria-pressed',!!state.fav[current]);btn.title=state.fav[current]?'取消收藏':'收藏本課';btn.setAttribute('aria-label',btn.title)
  if(!$('#side').contains(document.activeElement))side()
 }
})
const iconBtn=(action,name,label,extra='')=>'<button class="icon" data-a="'+action+'" aria-label="'+label+'" title="'+label+'" '+extra+'>'+I(name,19)+'</button>'
function head(){
 document.documentElement.classList.toggle('dark',!!state.dark)
 $('#head').innerHTML=iconBtn('menu','menu','課程目錄','id="hamb" aria-controls="side" aria-expanded="false"')+
 '<a href="#'+current+'" class="brand"><img src="learn/mark.svg" alt="" width="34" height="34">Harbor<span>Rust 實戰教室</span></a><nav aria-label="主選單">'+
 [['lesson','book','課程'],['lab','lab','實驗室'],['notes','note','我的筆記']].map(([a,b,c])=>'<a href="#'+(a==='lesson'?current:a)+'" '+((a===mode||mode==='field'&&a==='lab')?'aria-current="page"':'')+'>'+I(b)+c+'</a>').join('')+'</nav>'+
 '<button data-a="search" class="search">'+I('search')+'<span>搜尋課程與程式碼</span><kbd>⌘ K</kbd></button>'+iconBtn('theme',state.dark?'sun':'moon',state.dark?'切換淺色':'切換深色')+iconBtn('library','download','教材下載與使用指南')
 $('.search').setAttribute('aria-label','搜尋課程與程式碼')
 if(!/Mac|iPhone|iPad/.test(navigator.platform))$('kbd').textContent='Ctrl K'
}
function side(){
 const list=ids.filter(k=>k[0]===book), n=list.filter(k=>state.done[k]).length, old=$('#topics')?.scrollTop||0
 $('#side').innerHTML='<div class="choose">'+I('layers',20)+'<label class="sr" for="book">切換教材</label><select id="book">'+Object.entries(books).map(([k,b])=>'<option value="'+k+'" '+(k===book?'selected':'')+'>'+b+'</option>').join('')+'</select>'+I('down',16)+'</div><a class="fieldLink" href="#field/l01">'+I('lab',16)+' 資料擷取與工業通訊</a><div id="topics">'+
 list.map(k=>(groups[book][+k.slice(1)]?'<h3>'+groups[book][+k.slice(1)]+'</h3>':'')+'<a href="#'+k+'" '+(k===current&&mode==='lesson'?'aria-current="page"':'')+'><span>'+num(k)+'</span>'+esc(title(k))+'<i class="'+(state.done[k]?'done':'')+'">'+(state.done[k]?I('check',13)+'<span class="sr">已通過</span>':'')+'</i></a>').join('')+
 '</div><div class="progress"><div>本冊進度 <b>'+n+' / '+list.length+'</b></div><progress max="'+list.length+'" value="'+n+'" aria-label="本冊通過題數"></progress></div>'
 $('#topics').scrollTop=old
 const a=$('#topics [aria-current]');if(a){let box=a.getBoundingClientRect(),r=$('#topics').getBoundingClientRect();if(box.top<r.top||box.bottom>r.bottom)$('#topics').scrollTop+=box.top-r.top-65}
 $('#book').onchange=e=>{book=e.target.value;side();$('#topics').scrollTop=0;$('#book').focus()}
}
function route(){
 const raw=location.hash.slice(1)
 if(raw==='content')history.replaceState(null,'','#'+current)
 let [id,t,line]=raw.split('/')
 if(!id||id==='content')id=current
 if(!Object.hasOwn(lessons,id)&&!['notes','lab','field','guide','intro'].includes(id)){id=current;t=''}
 if($('#modal').open)$('#modal').close()
 toggleSide(false)
 mode=lessons[id]?'lesson':id
 if(mode==='lesson'){if(id!==current)step=0;current=id;book=id[0];state.last=id;save()}
 head();side()
 const main=$('#content')
 main.innerHTML='<div class="wrap"></div>'
 if(mode==='lesson')lesson(t)
 else if(mode==='notes')notebook()
 else if(mode==='lab')renderLab()
 else if(mode==='field')Field.render(t)
 else $('.wrap').innerHTML='<a href="#'+current+'">← 返回課程</a><div class="reader">'+(id==='guide'?guide:intro)+'</div>'
 enhance()
 document.title=(mode==='lesson'?title(current):mode==='notes'?'我的筆記':mode==='field'?$('.field h1').textContent:mode==='lab'?'訂單實驗室':'閱讀指南')+' · Harbor Rust'
 window.scrollTo(0,0)
 main.focus({preventScroll:true})
 if(searchTerm){findInLesson(searchTerm);searchTerm=''}
 else if(line)jump(line)
}
function jump(id){const a=document.getElementById(id);if(a){a.scrollIntoView({block:'center'});a.classList.add('lit');setTimeout(()=>a.classList.remove('lit'),2600)}}
function lesson(t){
 const d=lessons[current], parts={...(current==='c2'?{demo:''}:{}),...d.parts}
 tab=Object.hasOwn(parts,t)?t:Object.keys(parts)[0]
 let group=Object.entries(groups[book]).filter(([i])=>+current.slice(1)>=i).at(-1)[1]
 const lead=current==='c2'?'把一個 String 傳給函式後，原本的變數還能用嗎？':d.lead||d.name.split('｜')[1]||''
 const mark=state.fav[current],idx=ids.indexOf(current)
 const choices=Object.keys(parts)
 $('.wrap').innerHTML='<div class="crumb"><span>'+books[book]+I('right',14)+group+I('right',14)+'第 '+num(current)+' 課</span><div>'+iconBtn('favorite','save',mark?'取消收藏':'收藏本課','aria-pressed="'+!!mark+'"')+iconBtn('edit','edit','寫筆記')+'</div></div>'+
 '<h1>'+esc(title(current))+(current==='c2'?'<small>Ownership &amp; Move</small>':'')+'</h1>'+(lead?'<p class="lead">'+esc(lead)+'</p>':'')+
 '<nav class="tabs" aria-label="課程內容">'+choices.map(k=>'<a href="#'+current+'/'+k+'" '+(k===tab?'aria-current="page"':'')+'>'+(icons[k]?I(icons[k]):'')+(k==='compare'&&book==='s'?'遷移推演':labels[k])+'</a>').join('')+'</nav><section id="page"></section>'+
 '<div class="end">'+(idx?'<a href="#'+ids[idx-1]+'">'+I('left')+'上一課</a>':'<span></span>')+
 (tab!=='quiz'&&!state.done[current]?'<a class="btn" href="#'+current+'/quiz">試做本課練習 '+I('arrow')+'</a>':idx<ids.length-1?'<a class="btn" href="#'+ids[idx+1]+'">下一課　'+esc(title(ids[idx+1]))+I('arrow')+'</a>':'<a class="btn" href="#notes">查看學習紀錄</a>')+'</div>'
 if(tab==='demo')demo()
 else if(tab==='quiz')quiz()
 else {
  let source=parts[tab], related=''
  const map=[16,17,18,19,20,21,22,23,24,25,42,43]
  if(book==='m') related='<a href="#c'+map[+current.slice(1)-1]+'">主冊第 '+map[+current.slice(1)-1]+' 課 · 專案背景 →</a>'
  if(book==='c'&&map.includes(+current.slice(1))) related='<a href="#m'+String(map.indexOf(+current.slice(1))+1).padStart(2,'0')+'/src">讀這個檔案的逐行解說 →</a>'
  if(book==='s'&&tab==='compare')source=source.replace(/對讀 Harbor 主冊第 (\d+) [課節]/g,(_,n)=>'<a href="#c'+Number(n)+'">對讀主冊第 '+n+' 課 →</a>')
  if(current==='c2'&&tab==='map')source+='<p>兩條路徑的差別在於型別。u32 實作 Copy，String 需要唯一的釋放責任。請回到互動演示，比較第 8、9 行的狀態。</p>'
  $('#page').innerHTML='<div class="reader">'+source+'</div>'+related
 }
 const nav=$('.tabs'),a=nav.querySelector('[aria-current]');nav.scrollLeft=Math.max(0,a.offsetLeft-nav.offsetLeft-60)
}
function quiz(){
 let failed=state.wrong[current]?1:0
 const d=lessons[current], [q,correct,b,c,explain]=d.q
 const pos=(ids.indexOf(current)*7+current.charCodeAt(0)+Math.floor(ids.indexOf(current)/4))%3
 const answers=[b,c];answers.splice(pos,0,correct)
 $('#page').innerHTML='<div class="quiz"><div class="over">'+(state.done[current]?'已答對 · 可再練習':state.wrong[current]?'待複習':'單選題')+'</div><h2>'+esc(q)+'</h2>'+answers.map((a,i)=>'<button data-answer="'+i+'"><b>'+'ABC'[i]+'</b>'+esc(a)+'</button>').join('')+'<div role="status" id="feedback"></div></div><div class="reader">'+d.parts.quiz+'</div>'
 $$('[data-answer]').forEach((btn,i)=>btn.onclick=()=>{
  const ok=i===pos
  $$('[data-answer]').forEach(b=>b.className='')
  btn.className=ok?'yes':'no'
  if(!ok)failed++
  $('.quiz .over').textContent=ok?'已答對 · 可再練習':'待複習'
  const help=current[0]==='m'?'src':current[0]==='s'?'rs':'read'
  $('#feedback').innerHTML=!ok&&failed===1?'<strong>再想一次</strong>　'+esc(hints[current])+' <a href="#'+current+'/'+help+'">回看原例 →</a>':'<strong>'+(ok?'答對了':'再試一次')+'</strong>　'+esc(explain)
  if(ok){state.done[current]=1;delete state.wrong[current]}else{state.wrong[current]=1;delete state.done[current]}
  save();side()
 })
}

const stages=[
 [6,'建立字串','raw','String::from 在堆積區配置字串。此時只有 raw 擁有這份資料。','TEA'],
 [8,'複製數值','raw','第 7 行建立 count。下一行複製 u32 的值，count 和 saved 都是 3，字串仍屬於 raw。','TEA'],
 [9,'交出所有權','name','進入 label 時，字串移給參數 name。回到 main 後再讀 raw 會觸發 E0382。','TEA'],
 [2,'原地修改','name','push_str 把 -01 接在尾端。若原有容量不夠，緩衝區可能重新配置。','TEA-01'],
 [3,'回傳字串','sku','第 3 行的尾端表達式把字串傳回第 9 行。sku 成為新的擁有者，raw 仍不可用。','TEA-01'],
 [12,'讀取結果','sku','兩個斷言都成立。格式化時借用資料，輸出 TEA-01 × 3，sku 仍持有字串。','TEA-01'],
 [13,'離開作用域','—','main 結束，sku 離開作用域。String 的 Drop 釋放緩衝區，沒有第二個擁有者要釋放它。','已釋放']
]
function parcel(name,value){
 const empty=step===6
 return '<svg class="parcel" viewBox="0 0 360 157" role="img" aria-label="'+(empty?'緩衝區已釋放':name+' 擁有字串 '+value)+'">'+
 '<defs><linearGradient id="box" x2="0.2" y2="1"><stop stop-color="#ffd190"/><stop offset="1" stop-color="#ffa960"/></linearGradient><linearGradient id="shadeBox" x2="1" y2=".9"><stop stop-color="#fa9947"/><stop offset="1" stop-color="#e47428"/></linearGradient></defs>'+
 '<g transform="translate(222 4)"><path d="M-49 112 19 82 91 110 25 143Z" fill="#9a7654" opacity=".13"/><g '+(empty?'opacity=".18"':'')+' stroke-width="1.45" stroke="#bd641f" stroke-linejoin="round"><path fill="#ffdda2" d="M-43 44 14 16 72 43 14 72Z"/><path fill="url(#box)" d="M-43 44 14 72V134L-43 104Z"/><path fill="url(#shadeBox)" d="M14 72 72 43V104L14 134Z"/><path fill="#ffeccc" stroke="#dc9445" stroke-width=".9" d="M-23 34 34 61V83L48 76V55L-9 27Z"/><path d="m-15 59 57-29" stroke="#c47a30" stroke-width="1.1"/><g transform="matrix(1 .5 0 1 -34 66)" stroke="none"><rect width="38" height="23" rx="2" fill="#fff8e8"/><text x="19" y="14" font-family="monospace" font-weight="bold" font-size="'+(value.length>3?8:12)+'" text-anchor="middle" fill="#744019">'+(empty?'':value)+'</text></g><path d="m50 98 0-11 -3 6m3-6 3 3m6 4v-11l-3 6m3-6 3 3m-16 17 17-8" stroke="#864018" fill="none" stroke-width="2"/></g></g>'+
 '<g fill="none" stroke="currentColor" stroke-width="1.9" '+(empty?'opacity=".4"':'')+'><path stroke-dasharray="4 4" d="M116 81h53"/>'+(empty?'':'<path d="m161 75 8 6-8 6"/>')+'<rect x="29" y="61" width="86" height="40" rx="9" fill="var(--tint)"/></g><text x="72" y="87" text-anchor="middle" fill="currentColor" font-family="monospace" font-size="18" font-weight="bold">'+name+'</text></svg>'
}
function demo(){
 const box=document.createElement('div');box.innerHTML=lessons.c2.parts.read
 const code=box.querySelector('pre').innerHTML.trimEnd().split('\n')
 $('#page').innerHTML='<section class="demo"><div class="columns"><div class="editor"><div class="toolbar"><i class="rustlogo">R</i> e02.rs <div>'+iconBtn('copydemo','copy','複製程式碼')+iconBtn('full','expand','放大程式碼')+'</div></div><pre tabindex="0" aria-label="Rust 程式碼">'+code.map((s,i)=>'<span class="sourceLine" data-n="'+(i+1)+'">'+s+'</span>').join('')+'</pre></div><div class="scene"><div class="sceneHead">'+I('layers',18)+' 所有權變化 <span>String</span></div><div id="frame" aria-live="polite"></div></div></div>'+
 '<div class="controls">'+iconBtn('reset','reset','重新演示')+'<span id="stepLabel"></span><div id="track">'+stages.map((s,i)=>'<button aria-label="步驟 '+(i+1)+' '+s[1]+'" data-step="'+i+'"></button>').join('')+'</div><button data-a="prev" class="btn alt">'+I('left',16)+'上一步</button><button data-a="next" class="btn"></button></div></section>'+
 '<section class="after"><h2>為什麼 count 還能用，raw 卻不行？</h2><p>第 8、9 行看起來都把資料交給了另一個名稱。差別在於 <code>u32</code> 實作了 <code>Copy</code>，而 <code>String</code> 持有一塊需要釋放的緩衝區。試著走到第 3 步，看看誰接手了它。</p><details><summary>如果要保留原本的「TEA」呢？</summary><p>若兩份字串都要獨立使用，可改寫為 <code>let sku = label(raw.clone());</code>，代價是複製內容。若只想讀長度，傳入 <code>&amp;str</code> 就夠了。<a href="#c3">下一課看借用與切片 →</a></p></details></section>'
 draw()
}
function draw(){
 const [n,label,name,text,value]=stages[step]
 $$('.sourceLine').forEach((e,i)=>e.classList.toggle('active',i===n-1))
 $('#frame').innerHTML='<div class="drawing">'+parcel(name,value)+'</div><div class="caption"><h2><span>0'+(step+1)+'</span>'+label+'</h2><p>'+text+'</p></div>'
 $('#stepLabel').textContent=(step+1)+' / '+stages.length
 $$('[data-step]').forEach((e,i)=>{e.className=i<=step?'on':'';e.setAttribute('aria-pressed',i===step)})
 $('[data-a="prev"]').disabled=!step
 $('[data-a="next"]').innerHTML=step===6?'做練習'+I('arrow',16):'下一步'+I('right',16)
}
function toggleSide(on){
 $('#content').inert=on
 for(const el of $$('#head > :not(#hamb),.skip'))el.inert=on
 if(on)$('#side').setAttribute('role','navigation')
 else $('#side').removeAttribute('role')
 document.body.classList.toggle('drawer',on);$('#shade').hidden=!on
 $('#hamb')?.setAttribute('aria-expanded',on)
 if(on)$('#book').focus()
}
function modal(title,content,type=''){
 const m=$('#modal')
 m.className=type
 m.innerHTML='<div class="dialogBar"><h2 id="modalTitle">'+esc(title)+'</h2>'+iconBtn('close','close','關閉')+'</div><div class="inside">'+content+'</div>'
 m.showModal()
}
let searchTerm=''
function normal(s){return s.toLowerCase().replace(/\s+/g,' ')}
// Use the same whitespace rules as the index. Map each normalized character
// back to its UTF-16 range so a match may cross tokens and indented lines.
function findInLesson(term){
 const needle=normal(term).trim()
 if(!needle)return
 const host=$('#page')
 const walk=document.createTreeWalker(host,NodeFilter.SHOW_TEXT)
 const ranges=[],chunks=[]
 let raw='',lastSpace=false
 while(walk.nextNode()){
  const node=walk.currentNode
  if(node.parentElement.closest('svg,button.icon'))continue
  const start=raw.length
  raw+=node.data
  chunks.push({node,start,end:raw.length})
 }
 let text=''
 for(let j=0;j<raw.length;j++){
  const space=/\s/.test(raw[j])
  if(!space||!lastSpace){
   const v=space?' ':raw[j].toLowerCase()
   text+=v
   for(let n=0;n<v.length;n++)ranges.push(j)
  }
  lastSpace=space
 }
 const index=text.indexOf(needle)
 if(index<0)return
 const from=ranges[index],to=ranges[index+needle.length]??raw.length
 let first
 for(const {node,start,end} of chunks){
  if(end<=from||start>=to||!node.length)continue
  const r=document.createRange()
  r.setStart(node,Math.max(0,from-start))
  r.setEnd(node,Math.min(node.length,to-start))
  const mark=document.createElement('mark')
  r.surroundContents(mark)
  for(let el=mark.parentElement;el&&el!==host;el=el.parentElement){
   if(el.tagName==='DETAILS')el.open=true
   if(el.id==='modelAnswer'&&el.hidden)$('[data-reveal]').click()
  }
  first??=mark
 }
 if(first){
  first.tabIndex=-1
  first.focus({preventScroll:true})
  first.scrollIntoView({block:'center',inline:'center'})
 }
}
function search(){
 modal('搜尋全部教材','<input type="search" id="q" placeholder="試試看：所有權、HashMap、回滾" aria-label="搜尋課名、原始碼與內文"><p id="matches" role="status"></p><div id="results"></div>')
 const input=$('#q')
 input.focus()
 if(!window.searchIndex){
  window.searchIndex=ids.map(id=>{
   const d=lessons[id]
   const text={title:d.name+' '+(d.lead||'')+' '+title(id)+' '+(d.file||'')+' '+id}
   for(let [k,s] of Object.entries(d.parts)){
     let el=document.createElement('div')
     el.innerHTML=s.replace(/<svg[\s\S]*?<\/svg>/gi,' ')
     text[k]=el.textContent.replace(/\s+/g,' ')+(k==='quiz'?' '+d.q[0]:'')
   }
   return {id,text}
  })
 }
 input.oninput=()=>{
  let q=normal(input.value).trim(),results=[]
  for(let {id,text} of window.searchIndex) for(let [k,s] of Object.entries(text)){
    const i=s.toLowerCase().indexOf(q)
    if(i<0)continue
    results.push({id,k,s,i})
    if(!q)break
  }
  results.sort((a,b)=>Number(b.k==='title')-Number(a.k==='title'))
  $('#matches').textContent=results.length?results.length+' 筆結果':'查無符合的單元，試著縮短關鍵字。'
  $('#results').innerHTML=results.map(({id,k,s,i})=>'<a href="#'+id+(k==='title'?'':'/'+k)+'"><small>'+books[id[0]]+' · '+num(id)+(labels[k]?' / '+labels[k]:'')+'</small><b>'+esc(title(id))+'</b>'+(q?'<span>'+esc(s.slice(Math.max(i-20,0),i))+'<mark>'+esc(s.slice(i,i+q.length))+'</mark>'+esc(s.slice(i+q.length,i+q.length+40))+'</span>':'')+'</a>').join('')
 }
 input.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing)$('#results a')?.click()}
 input.oninput()
}
let memoOriginal=''
function edit(){
 modal(title(current)+' · 課堂筆記','<label for="memo">本課筆記</label><textarea id="memo" placeholder="寫下假設、實測輸出，或留給下次的問題。" maxlength="12000"></textarea><div id="conflict" role="alert"></div><p>只存在這個瀏覽器，清空文字再儲存即可刪除。</p><button class="btn" data-a="save">儲存筆記</button>')
 memoOriginal=state.notes[current]||''
 $('#memo').value=memoOriginal
 $('#memo').focus()
}
function saveMemo(){
 const draft=$('#memo').value.trim()
 const other=persistent?(readState().notes[current]||''):(state.notes[current]||'')
 if(other!==memoOriginal&&other!==draft){
  const conflict=$('#conflict')
  conflict.innerHTML='<b>另一個分頁剛更新這一課。</b><p>你的草稿仍在上方，已儲存的版本如下。請先比對，再決定保留哪一份。</p><pre></pre><div class="actions"><button class="btn alt" data-a="keep">讀入已儲存版本</button><button class="btn alt" data-a="merge">合併兩份文字</button></div><p>再次按「儲存筆記」才會以上方文字取代已儲存版本。</p>'
  conflict.querySelector('pre').textContent=other||'（已刪除）'
  const memo=$('#memo'),merge=conflict.querySelector('[data-a="merge"]')
  function choose(text){
   memo.value=text
   memo.oninput=null
   conflict.replaceChildren()
   memo.focus()
  }
  conflict.querySelector('[data-a="keep"]').onclick=()=>choose(other)
  memo.oninput=()=>{
   const latest=memo.value.trim()
   const large=other.length+latest.length+2>memo.maxLength
   merge.disabled=!other||!latest||large
   merge.textContent=large?'合併會超過 12,000 字元':'合併兩份文字'
  }
  memo.oninput()
  merge.onclick=()=>choose(other+'\n\n'+memo.value.trim())
  memoOriginal=other
  conflict.scrollIntoView({block:'nearest'})
  return
 }
 if(persistent)baseline.notes[current]=other||undefined
 state.notes[current]=draft
 save();closeDialog()
 if(persistent)toast(draft?'筆記已儲存':'筆記已清空')
}
function notebook(){
 const sets=[['待複習','wrong'],['課堂筆記','notes'],['收藏','fav'],['已答對','done']]
 $('.wrap').innerHTML='<h1>我的筆記</h1><p class="lead">'+(persistent?'學習紀錄保存在這個瀏覽器，清除網站資料前請先下載。':'目前無法寫入瀏覽器，請在關閉前下載紀錄。')+'</p><button class="btn alt" data-a="export">'+I('download')+'下載學習紀錄</button> <a href="#'+current+'">繼續上課 →</a>'+sets.map(([name,field])=>{
  const keys=ids.filter(k=>state[field][k])
  return '<section class="notes"><h2>'+name+' · '+keys.length+'</h2>'+(keys.map(k=>'<a href="#'+k+(field==='wrong'?'/quiz':'')+'"><small>'+books[k[0]]+' / '+num(k)+'</small> '+esc(title(k))+(field==='notes'?'<p>'+esc(state.notes[k])+'</p>':'')+'</a>').join('')||'<p>'+({wrong:'答錯的題目會留在這裡，答對後移除。',notes:'點課名上方的鉛筆，就能寫下本課筆記。',fav:'點書籤圖示，收藏想回頭看的課程。',done:'通過隨堂練習後，進度會自動更新。'}[field])+'</p>')+'</section>'}).join('')
}
function library(){
 modal('教材下載與使用指南','<div class="downloads"><a href="Rust-Offline.zip" download>原版教材與專案離線包 ↓</a><a href="library.html">免腳本閱讀版與 PDF →</a><a href="#guide">三語範例執行指南</a><a href="#intro">專案閱讀路線與檔案索引</a><a href="interactive/harbor/README.md">專案 README.md</a></div><p>解壓原版教材後，從 interactive/harbor 執行主專案。語法範例在 atlas，模組實驗在 modules。課堂演示是步驟推演，頁面不會編譯或傳送你的程式碼。</p>')
}

function copy(text){
 const fallback=()=>{modal('選取並複製程式碼','<textarea id="manual" readonly aria-label="原始碼"></textarea>');$('#manual').value=text;$('#manual').select()}
 if(!navigator.clipboard)return fallback()
 navigator.clipboard.writeText(text).then(()=>toast('已複製程式碼')).catch(fallback)
}
// Compare a learner's prediction with the published output. Never execute
// visitor input. A single terminal newline is optional, other spacing matters.
function outputPractice(){
 const result=$('#page .result')
 if(!result)return
 const isTest=Number(current.slice(1))>=50
 const answer=isTest?String(Number(current.slice(1))-49):result.querySelector('pre').textContent
 const lines=answer.split('\n')
 const form=document.createElement('form')
 form.className='predict'
 form.innerHTML='<label for="guess">'+(isTest?'預測會執行幾個測試':'先寫出你預測的輸出')+'</label>'+
 '<p id="rule">'+(isTest?'只填測試數量。編譯和載入模組不算一個測試。':'逐行輸入，保留空格與大小寫。最後一個換行可省略。')+'這裡只核對教材原始範例。要驗證修改後的程式，請按「編輯執行」。</p>'+
 '<textarea id="guess" rows="'+Math.max(1,lines.length)+'" aria-describedby="rule" maxlength="500" spellcheck="false" autocapitalize="off"></textarea>'+
 '<div class="actions"><button class="btn">核對答案</button><button class="btn alt" type="button" data-reveal aria-expanded="false" aria-controls="modelAnswer">顯示答案</button></div><p role="status"></p>'
 result.before(form)
 result.hidden=true
 result.id='modelAnswer'
 const toggle=form.querySelector('[data-reveal]')
 function reveal(visible){
  result.hidden=!visible
  toggle.textContent=visible?'隱藏答案':'顯示答案'
  toggle.setAttribute('aria-expanded',visible)
 }
 toggle.onclick=()=>reveal(result.hidden)
 const input=form.querySelector('textarea'),response=form.querySelector('[role=status]')
 input.oninput=()=>{response.textContent='';reveal(false)}
 form.onsubmit=event=>{
  event.preventDefault()
  const actual=input.value.replace(/\n$/,'')
  let feedback
  if(!actual)feedback='先寫下你的預測，或點「顯示答案」查看驗收值。'
  else if(actual===answer){
   feedback=isTest?'答對了，與原始範例的測試數量相符。再檢查所有測試是否都通過，且沒有被略過。':'與原始範例的輸出完全相符。試試「隨堂練習」中的變更題。'
   reveal(true)
  }else if(isTest)feedback='再數一次有測試標記的函式或方法，不必計入受測函式。'
  else{
   const rows=actual.split('\n')
   const diff=lines.findIndex((line,i)=>line!==rows[i])
   if(diff===-1)feedback='從第 '+(lines.length+1)+' 行開始有多餘的輸出。'
   else if(rows[diff]===undefined)feedback='少了第 '+(diff+1)+' 行，回頭找下一次輸出。'
   else feedback='第 '+(diff+1)+' 行不同。'+(rows[diff].trim()===lines[diff].trim()?'核對首尾空格。':'核對這一行的值、分隔符號與大小寫。')
  }
  response.textContent=actual&&actual!==answer?'比對原始範例時，'+feedback:feedback
 }
}

function enhance(){
 if(mode==="lesson")Studio.attach(current,tab)
 if(mode==='lesson'&&current[0]==='s'&&['py','go','rs'].includes(tab))outputPractice()
 $$('.reader a[href^="#"]').forEach(a=>{
   let id=a.hash.slice(1)
   if(id==='syntax')a.href='#c0/read/syntax'
   if(id==='toc')a.href='#guide'
   if(id==='start'||id==='library')a.href='#intro'
   if(/^m\d\d-/.test(id)){
    const [m,t,l]=id.split('-');a.href='#'+m+'/'+t+(l?'/'+id:'')
   }
 })
 $$('.reader .bar').forEach(e=>{
  const area=e.nextElementSibling
  if(!area)return
  e.insertAdjacentHTML('beforeend',iconBtn('snippet','copy','複製程式碼'))
  e.lastChild.onclick=()=>copy(area.tagName==='PRE'?area.textContent:[...area.querySelectorAll('.line>code,.row>code')].map(t=>t.textContent).join('\n')+'\n')
 })
 $$('.reader figure').forEach(f=>{
  const cap=f.querySelector('figcaption')
  if(!cap)return
  const label=cap.textContent
  cap.insertAdjacentHTML('beforeend',iconBtn('figure','expand','放大圖表'))
  cap.lastChild.onclick=()=>{
   zoom=1
   modal(label,'<div class="actions">'+iconBtn('out','minus','縮小')+'<span id="scale">100%</span>'+iconBtn('in','plus','放大')+'</div><div id="diagram" tabindex="0"></div>','wide')
   const svg=f.querySelector('svg[role=img]').cloneNode(true)
   svg.style.width='100%';svg.style.minWidth='0';svg.querySelectorAll('[id]').forEach(n=>n.id='zoom-'+n.id)
   $('#diagram').innerHTML=svg.outerHTML.replaceAll('url(#','url(#zoom-')
  }
 })
 if(mode==='lesson'&&current[0]==='m'&&tab==='compare'){
  const cases=$$('.reader table:first-of-type tbody tr').filter(r=>r.closest('table')===$('.reader table'))
  for(const row of cases){
   const cell=row.cells[0],arg=cell.textContent
   cell.innerHTML='<button class="pick">'+esc(arg)+'</button>'
   cell.firstChild.onclick=()=>{
    $$('[data-command]').forEach(c=>c.textContent=c.dataset.command+' '+arg)
    $('.predicted').textContent=row.cells[1].textContent
    for(const r of cases)r.classList.toggle('lit',r===row)
    $('.reader .cmd').scrollIntoView({block:'center'})
   }
  }
  $('.reader .cmd')?.insertAdjacentHTML('beforebegin','<p class="hint">點表格第一欄切換參數，核對三條命令與預期輸出。這裡使用隨書測資，不會啟動編譯器。</p>')
 }
}
// Recorded from the CLI on a fresh database. These events are independent
// of the editable order simulator above.
function timeline(){
 const section=document.createElement('section')
 section.className='timeline'
 section.innerHTML='<p class="over">實機紀錄 · demo.sh</p><h2>一張預約單，為什麼有兩筆流水？</h2>'+
 '<p>這裡換一份獨立資料。先收 A 10 件、B 5 件，再用同一張訂單預約 A 3 件、B 1 件，重送後確認。移到第 3 筆，找出哪一種讀法只記到半張單。</p>'+
 '<label for="point">回放至序號 <output id="seq" for="point"></output></label>'+
 '<input type="range" id="point" min="0" max="6" step="1" value="3">'+
 '<div id="ticks" class="actions">'+['起點','收 A','收 B','預留 A','預留 B','售出 A','售出 B'].map((v,i)=>'<button data-seq="'+i+'">'+i+' '+v+'</button>').join('')+'</div>'+
 '<div id="trace" aria-live="polite"></div><details><summary>如何重現這七組結果？</summary>'+
 '<p>資料來自 Harbor 的實際 CLI 輸出。請在 interactive/harbor 目錄用全新的示範資料庫啟動服務，再於同一目錄的另一個終端機依序執行下列指令。兩邊的 HARBOR_DB 必須指向同一個檔案。驗收程式會自行執行 demo.sh。</p>'+
 '<pre tabindex="0">python3 tests/demo_check.py\ncargo run --locked -- snapshot 3\ncargo run --locked -- committed 3</pre>'+
 '<p>改用 5 試試看。重送沒有多記一筆，所以 5、6 才是確認事件。<a href="#m07/src">查閱 history.rs 的回放邏輯 →</a></p></details>'
 $('.lab').closest('.wrap').append(section)
 const point=$('#point')
 function table(name,rows){
  const html=rows.map(r=>'<tr><th scope="row">'+r.sku+'</th><td>'+r.available+'</td><td>'+r.held+'</td><td>'+r.sold+'</td></tr>').join('')
  return '<div><h3>'+name+'</h3><table aria-label="'+name+'"><thead><tr><th>品項</th><th>可用</th><th>預留</th><th>已售</th></tr></thead><tbody>'+(html||'<tr><td colspan="4">尚未收貨</td></tr>')+'</tbody></table></div>'
 }
 function update(){
  const i=point.valueAsNumber,[rows,report]=traceData[i]
  $('#seq').textContent=i+' / 6'
  $$('[data-seq]').forEach(b=>b.setAttribute('aria-pressed',Number(b.dataset.seq)===i))
  const why=i===3?'逐列回放只讀到 A 的預留，B 還沒扣。這兩列一起提交，所以最後完整的狀態停在第 2 筆。':i===5?'A 已出現在售出欄，但 B 還在預留欄。同張單的確認要到第 6 筆才完整，所以交易查詢返回第 4 筆。':i===0?'沒有事件，兩個查詢都回傳空的庫存清單。':'這裡是已提交交易的結尾。兩種讀法得到相同的庫存。'
  $('#trace').innerHTML='<div class="pairs">'+table('snapshot '+i,rows)+table('committed '+i+' → '+report.through,report.stock)+'</div><p>'+why+'</p>'
 }
 point.oninput=update
 $$('[data-seq]').forEach(btn=>btn.onclick=()=>{point.value=btn.dataset.seq;update()})
 update()
}

function renderLab(){
 $('.wrap').innerHTML='<div class="over">HARBOR / 訂單實驗室</div><h1>一張訂單，兩個品項</h1><p class="lead">A 有 5 件、B 有 4 件。先預約 A 的 3 件，再試著預約 B 的 5 件。A 會被扣掉嗎？</p><div class="lab"><div class="fields"><label>B 的需求量<input type="number" id="qty" min="1" max="9" step="1" value="5"></label><button class="btn" data-order="hold">預約 / 重送</button><label>現在時間（秒）<input type="number" id="clock" min="100" max="9999" value="100"></label></div><div class="actions">'+[['confirm','確認'],['cancel','取消'],['expire','逾期釋放'],['clear','重設']].map(([k,s])=>'<button class="btn alt" data-order="'+k+'">'+s+'</button>').join('')+'</div><div id="outcome" aria-live="polite"></div><h3>操作紀錄</h3><ol id="history"></ol></div><div class="reader"><h3>在同一張訂單上試三件事</h3><ol><li>先送出預設數量，再把 B 改成 4。第一次交易整筆回滾，第二次才會建立訂單。</li><li>保持 B 為 4 再送一次，然後改成 2 重送。比較原單重送和識別碼重用的差異。</li><li>假設在第 100 秒建立預約，將時間調到 160，依序按「確認」和「逾期釋放」。重設後，先在第 100 秒預約 B 的 4 件，於第 159 秒確認，再到第 160 秒重複確認。</li></ol><p>這是依 <a href="#m06/src">orders.rs</a> 與 <a href="#m02/src">domain.rs</a> 實作的單筆訂單模型。期限固定 60 秒。建立訂單最晚可選第 9999 秒，建單後能推進到第 10059 秒。時間只能前進。瀏覽器模擬狀態與數量，不連接 SQLite，也不模擬並行鎖或 I/O 故障。離開本頁會重設。要驗證正式程式，請做 <a href="#m06/compare">三語交易實驗</a>。</p></div>'
 $('.wrap').insertAdjacentHTML('afterbegin',Field.navigation('lab'))
 timeline()
 let order=null,now=100
 function show(message){
  $('#clock').max=order?'10059':'9999';$('#clock').min=String(now)
  const held=order?.status==='Held',sold=order?.status==='Confirmed'
  $('#outcome').innerHTML='<h3>'+(order?order.status+' · 到期秒數 '+order.expires:'尚未建立訂單')+'</h3><p>'+message+'</p><table><thead><tr><th>商品</th><th>可用</th><th>預留</th><th>已售</th></tr></thead><tbody>'+[[5,3],[4,order?.b||0]].map(([total,n],i)=>'<tr><td>'+(i?'B':'A')+'</td><td>'+(total-(held||sold?n:0))+'</td><td>'+(held?n:0)+'</td><td>'+(sold?n:0)+'</td></tr>').join('')+'</tbody></table>'
 }
 show('預約與重送共用相同的訂單編號。')
 $$('[data-order]').forEach(btn=>btn.onclick=()=>{
  let action=btn.dataset.order,b=$('#qty').valueAsNumber,t=$('#clock').valueAsNumber
  if(action==='clear'){renderLab();$('[data-order=clear]').focus();return}
  const limit=order?10059:9999
  if(!Number.isInteger(t)||t<now||t>limit)return show('請輸入 '+now+' 到 '+limit+' 之間的整數秒數。')
  if(action==='hold'&&(!Number.isInteger(b)||b<1||b>9))return show('B 的需求量必須是 1 到 9 之間的整數。')
  now=t
  let message
  if(action==='hold'){
   if(order)message=order.b===b?'原單重送，回傳 '+order.status+'，不再扣庫存。':'Reused · 同一個單號的數量不同，拒絕改單。'
   else if(b>4)message='Shortage · B 不足，A 的扣減也回滾。'
   else{order={b,status:'Held',expires:t+60};message='兩個品項一起預留，交易提交。'}
  }else if(!order)message='Missing · 查無這張訂單。'
  else{
   const to={confirm:'Confirmed',cancel:'Cancelled',expire:'Expired'}[action]
   if(order.status===to)message='原動作重送，不再異動數量。'
   else if(order.status!=='Held'||(t>=order.expires)!==(action==='expire'))message='Conflict · 狀態或期限不允許這個動作。'
   else{order.status=to;message=action==='confirm'?'預留量轉入已售。':'預留量歸還可用庫存。'}
  }
  show(message)
  const entry=document.createElement('li');entry.textContent=t+' 秒 · '+btn.textContent+(action==='hold'?' B × '+b:'')+' · '+message;$('#history').prepend(entry)
 })
}
function closeDialog(){if($('#modal').open)$('#modal').close()}
document.addEventListener('click',e=>{
 const a=e.target.closest('a')
 if(a?.getAttribute('href')?.startsWith('#')&&!e.ctrlKey&&!e.metaKey){
   if(a.hash==='#content'){
    e.preventDefault();$('#content').focus();$('#content').scrollIntoView();return
   }
   if(a.closest('#results')&&$('#q'))searchTerm=$('#q').value.trim().toLowerCase()
   closeDialog();toggleSide(false)
   if(a.hash===location.hash){e.preventDefault();if(a.hash==='#content')$('#content').focus();else route()}
   return
 }
 const btn=e.target.closest('button')
 if(!btn)return
 if(btn.dataset.step!==undefined){step=+btn.dataset.step;draw();return}
 switch(btn.dataset.a){
 case 'menu':toggleSide(!document.body.classList.contains('drawer'));break
 case 'theme':state.dark=!state.dark;save();head();$('[data-a=theme]').focus();break
 case 'favorite':state.fav[current]=!state.fav[current];save();btn.setAttribute('aria-pressed',!!state.fav[current]);btn.title=state.fav[current]?'取消收藏':'收藏本課';btn.setAttribute('aria-label',btn.title);if(persistent)toast(state.fav[current]?'已收藏本課':'已取消收藏');break
 case 'search':search();break
 case 'edit':edit();break
 case 'save':saveMemo();break
 case 'export':{
  const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([ids.map(k=>state.done[k]||state.notes[k]||state.fav[k]||state.wrong[k]?'## '+books[k[0]]+' '+num(k)+' '+title(k)+' '+(state.done[k]?'已通過':'')+(state.wrong[k]?'待複習':'')+(state.fav[k]?' 收藏':'')+'\n'+(state.notes[k]||'')+'\n':'').filter(Boolean).join('\n')||'尚無學習紀錄'],{type:'text/plain;charset=utf-8'}));a.download='Harbor-notes.txt';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1500);break}
 case 'library':library();break
 case 'close':closeDialog();break
 case 'reset':step=0;draw();break
 case 'prev':step=Math.max(0,step-1);draw();break
 case 'next':if(step===6)location.hash='c2/quiz';else{step++;draw()}break
 case 'copydemo':copy($$('.sourceLine').map(n=>n.textContent).join('\n')+'\n');break
 case 'full':modal('examples/e02.rs','<div class="editor"><pre tabindex="0">'+$('.editor pre').innerHTML+'</pre></div>','wide');break
 case 'in':case 'out':zoom=Math.max(.5,Math.min(4,zoom+(btn.dataset.a==='in'?.25:-.25)));$('#diagram svg').style.width=zoom*100+'%';$('#scale').textContent=zoom*100+'%';break
 }
})
$('#shade').onclick=()=>{toggleSide(false);$('#hamb').focus()}
document.addEventListener('keydown',e=>{
 if(e.key==='Tab'&&document.body.classList.contains('drawer')){
  const last=$$('#topics a').at(-1)
  if(e.shiftKey&&document.activeElement===$('#hamb')){e.preventDefault();last.focus()}
  else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();$('#hamb').focus()}
 }
 if(e.key==='Escape'&&!$('#modal').open&&document.body.classList.contains('drawer')){toggleSide(false);$('#hamb').focus()}
 if((e.metaKey||e.ctrlKey)&&e.key.toLowerCase()==='k'&&!$('#modal').open){e.preventDefault();if(document.body.classList.contains('drawer')){toggleSide(false);$('#hamb').focus()}search()}
})
window.addEventListener('hashchange',route)
window.addEventListener('resize',()=>{if(innerWidth>930)toggleSide(false)})
route()
