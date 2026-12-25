/* QilyLean CN In-Page Translation V7 | 2026-09-22
 * Front-end UI stays unchanged. Translation happens inside qilylean.cn via /translate.
 * The server-side preferred provider is Youdao Translate; credentials never reach the browser.
 */
(function(d,w){'use strict';
if(w.__qilyCnTranslateV3)return;w.__qilyCnTranslateV3=true;
var CONTROL_ID='qilyCnTranslateV3',MORE='__more__';
// International GitHub Pages is static: use the existing authorized .cn
// translation endpoint directly, avoiding a known failed /translate request per batch.
// Provider, source language and validated response format are unchanged.
var API_BASES=w.location.hostname==='qilylean.com'||w.location.hostname==='www.qilylean.com'?['https://qilylean.cn']:['','https://qilylean.cn'];
var LANGS=[
 ['ja','日本語 / Japanese'],['ko','한국어 / Korean'],['fr','Français / French'],['de','Deutsch / German'],
 ['es','Español / Spanish'],['ru','Русский / Russian'],['pt','Português / Portuguese'],['it','Italiano / Italian'],
 ['ar','العربية / Arabic'],['th','ไทย / Thai'],['vi','Tiếng Việt / Vietnamese'],['id','Bahasa Indonesia'],
 ['ms','Bahasa Melayu'],['tr','Türkçe / Turkish'],['pl','Polski / Polish'],['nl','Nederlands / Dutch']
];
/* Curated concise navigation labels: exact public menu semantics, not machine-split words. */
var NAV_KEYS=['home','capabilities','tools','lean','projects','trust','knowledge','resources','contact'];
var NAV_LABELS={
 'zh-TW':['首頁','能力體系','改善工具','精益生產','代表項目','信任中心','知識資產','資源協同','關於我們'],
 en:['Home','Capabilities','Lean Tools','Lean Production','Project Cases','Trust Center','Knowledge Assets','Resource Network','About Us'],
 ja:['ホーム','能力体系','改善ツール','リーン生産','代表事例','信頼センター','知識資産','資源連携','私たちについて'],
 ko:['홈','역량 체계','개선 도구','린 생산','주요 사례','신뢰 센터','지식 자산','자원 협력','소개'],
 fr:['Accueil','Capacités','Outils Kaizen','Production Lean','Projets clés','Centre de confiance','Actifs du savoir','Réseau de ressources','À propos'],
 de:['Start','Kompetenz','Kaizen-Tools','Lean-Produktion','Projekte','Vertrauen','Wissensbasis','Ressourcen','Über uns'],
 es:['Inicio','Capacidades','Herramientas Lean','Producción Lean','Proyectos','Confianza','Activos de conocimiento','Recursos','Sobre nosotros'],
 ru:['Главная','Компетенции','Lean-инструменты','Lean-производство','Проекты','Доверие','Активы знаний','Ресурсы','О нас'],
 pt:['Início','Competências','Ferramentas Lean','Produção Lean','Projetos','Confiança','Ativos de saber','Recursos','Sobre nós'],
 it:['Home','Competenze','Strumenti Lean','Produzione Lean','Progetti','Fiducia','Asset di conoscenza','Risorse','Chi siamo'],
 ar:['الرئيسية','القدرات','أدوات التحسين','الإنتاج الرشيق','المشاريع','مركز الثقة','أصول المعرفة','تعاون الموارد','من نحن'],
 th:['หน้าหลัก','ความสามารถ','เครื่องมือปรับปรุง','การผลิตแบบลีน','โครงการเด่น','ศูนย์ความเชื่อมั่น','สินทรัพย์ความรู้','เครือข่ายทรัพยากร','เกี่ยวกับเรา'],
 vi:['Trang chủ','Năng lực','Công cụ cải tiến','Sản xuất tinh gọn','Dự án tiêu biểu','Trung tâm tin cậy','Tài sản tri thức','Kết nối nguồn lực','Về chúng tôi'],
 id:['Beranda','Kapabilitas','Alat Kaizen','Produksi Lean','Proyek utama','Pusat kepercayaan','Aset pengetahuan','Jejaring sumber daya','Tentang kami'],
 ms:['Utama','Keupayaan','Alat Kaizen','Pengeluaran Lean','Projek utama','Pusat kepercayaan','Aset pengetahuan','Rangkaian sumber','Tentang kami'],
 tr:['Ana sayfa','Yetkinlikler','Kaizen araçları','Yalın üretim','Örnek projeler','Güven merkezi','Bilgi varlıkları','Kaynak ağı','Hakkımızda'],
 pl:['Start','Kompetencje','Narzędzia Lean','Produkcja Lean','Projekty','Centrum zaufania','Aktywa wiedzy','Sieć zasobów','O nas'],
 nl:['Home','Expertise','Lean-tools','Lean-productie','Projecten','Vertrouwen','Kennisassets','Netwerk','Over ons']
};
var EN_TERMS={
 'QILYLEAN OPERATING LOGIC｜制造运营资产闭环':'QILYLEAN OPERATING LOGIC | Closed-loop manufacturing operations assets',
 '01｜现场事实':'01 | Gemba facts','Gemba／问题／约束':'Gemba / Issues / Constraints',
 '02｜工程数据':'02 | Engineering data','CT／TT／WIP／产能':'CT / TT / WIP / Capacity',
 '03｜精益改善':'03 | Lean improvement','流动／节拍／损失':'Flow / Takt / Waste',
 '04｜质量保证':'04 | Quality assurance','标准／防错／闭环':'Standards / Error-proofing / Closed loop',
 '05｜数智固化':'05 | Digital standardization','ERP／MES／APS／看板':'ERP / MES / APS / Kanban',
 '06｜知识资产':'06 | Knowledge assets','SOP／模板／证据／复制':'SOP / Templates / Evidence / Replication',
 '代表项目清单':'Representative project cases','返回精选简报目录':'Back to featured briefs',
 'PROJECT CASES / LEAN / IE / SMART FACTORY | 代表项目':'PROJECT CASES | LEAN / IE / SMART FACTORY',
 '回到顶部':'Back to Top','上一网页':'Previous Page','本站搜索':'Site Search','分享当前':'Share Page'
};
var CACHE_PREFIX='qily-com-translate-v2:';
function curated(item,target){
 var nav=item.node.parentElement&&item.node.parentElement.closest('#qilyCnPrimaryNavigation>a[data-qily-nav-key]');
 if(nav&&NAV_LABELS[target]){
  var i=NAV_KEYS.indexOf(nav.getAttribute('data-qily-nav-key'));if(i>=0)return NAV_LABELS[target][i];
 }
 if(target==='en'&&Object.prototype.hasOwnProperty.call(EN_TERMS,item.core))return EN_TERMS[item.core];
 return null;
}
function readCache(target){
 var m=new Map();try{var a=JSON.parse(w.sessionStorage.getItem(CACHE_PREFIX+target)||'[]');if(Array.isArray(a))a.forEach(function(kv){if(Array.isArray(kv)&&kv.length===2&&typeof kv[0]==='string'&&typeof kv[1]==='string'&&kv[1].trim())m.set(kv[0],kv[1])})}catch(e){}return m;
}
function saveCache(target,m){
 try{var a=[],n=0;Array.from(m.entries()).reverse().some(function(kv){var size=kv[0].length+kv[1].length;if(a.length>=500||n+size>160000)return true;a.push(kv);n+=size;return false});w.sessionStorage.setItem(CACHE_PREFIX+target,JSON.stringify(a.reverse()))}catch(e){}
}
function fitNav(){
 var nav=d.querySelector('#qilyCnPrimaryNavigation');if(!nav)return;
 nav.removeAttribute('data-qily-nav-compact');nav.removeAttribute('data-qily-nav-language-rail');
 if(activeLanguage==='zh-CN'||activeLanguage==='zh-TW'||w.innerWidth<=1100)return;
 var links=Array.from(nav.querySelectorAll(':scope>a'));
 function overflow(){return links.some(function(a){return a.scrollWidth>a.clientWidth+1})}
 if(overflow())nav.setAttribute('data-qily-nav-compact','true');
 if(overflow())nav.setAttribute('data-qily-nav-language-rail','true');
}
var navResize=0;
w.addEventListener('resize',function(){w.clearTimeout(navResize);navResize=w.setTimeout(fitNav,120)},{passive:true});
var control=null,select=null,panel=null,status=null,records=null,activeLanguage='zh-CN',generation=0,controllers=[];
function option(s,v,t){var o=d.createElement('option');o.value=v;o.textContent=t;s.appendChild(o)}
function shouldSkip(node){
  var p=node.parentElement;if(!p)return true;
  return !!p.closest('script,style,noscript,template,textarea,input,select,option,code,pre,svg,[translate="no"],.qily-cn-translate,.brand,[data-qily-no-translate]');
}
function collect(){
  if(records)return records;
  records=[];
  var walker=d.createTreeWalker(d.body,NodeFilter.SHOW_TEXT,{acceptNode:function(node){
    var raw=node.nodeValue||'',core=raw.trim();
    if(!core||shouldSkip(node)||!/[㐀-鿿A-Za-z]/.test(core))return NodeFilter.FILTER_REJECT;
    return NodeFilter.FILTER_ACCEPT;
  }});
  var node;
  while((node=walker.nextNode())){
    var raw=node.nodeValue||'',core=raw.trim(),start=raw.indexOf(core),end=start+core.length;
    records.push({node:node,original:raw,core:core,prefix:raw.slice(0,start),suffix:raw.slice(end)});
  }
  return records;
}
function restore(){
  collect().forEach(function(r){if(r.node&&r.node.isConnected)r.node.nodeValue=r.original});
  d.documentElement.removeAttribute('data-qily-translation-language');
  d.documentElement.lang='zh-CN';
  activeLanguage='zh-CN';fitNav();
}
function batches(items,target,cache){
  var unique=new Map(),out=[],batch=[],chars=0;
  items.forEach(function(item){
    var fixed=curated(item,target);item.parts=[];
    if(fixed!==null){item.parts.push(fixed);return}
    var points=Array.from(item.core);
    for(var start=0;start<points.length;start+=4000){
      var core=points.slice(start,start+4000).join(''),part=item.parts.length;
      if(cache.has(core)){item.parts.push(cache.get(core));continue}
      item.parts.push('');
      if(!unique.has(core))unique.set(core,{core:core,refs:[]});
      unique.get(core).refs.push({record:item,part:part});
    }
  });
  unique.forEach(function(entry){
    var len=Array.from(entry.core).length;
    if(batch.length&&(batch.length>=20||chars+len>4600)){out.push(batch);batch=[];chars=0}
    batch.push(entry);chars+=len;
  });
  if(batch.length)out.push(batch);return out;
}
async function post(base,target,texts){
  var controller=new AbortController(),timer=w.setTimeout(function(){controller.abort()},65000);
  controllers.push(controller);
  try{
    var response=await fetch(base+'/translate',{
      method:'POST',
      mode:'cors',
      credentials:'omit',
      headers:{'Content-Type':'application/json','Accept':'application/json'},
      body:JSON.stringify({source_language:'zh-CN',target_language:target,texts:texts}),
      signal:controller.signal
    });
    var data=await response.json().catch(function(){return {}});
    if(!response.ok||!data.ok||!Array.isArray(data.translations)||data.translations.length!==texts.length||data.translations.some(function(text){return typeof text!=='string'||!text.trim()}))throw new Error(data.error||('HTTP '+response.status));
    return data;
  }finally{w.clearTimeout(timer);controllers=controllers.filter(function(item){return item!==controller})}
}
async function translateBatch(target,batch){
  var last;
  for(var i=0;i<API_BASES.length;i++){
    try{return await post(API_BASES[i],target,batch.map(function(r){return r.core}))}
    catch(error){last=error}
  }
  throw last||new Error('Translation unavailable');
}
function label(target){var item=LANGS.find(function(x){return x[0]===target});return target==='zh-TW'?'中文繁体':target==='en'?'English':item?item[1]:target}
function syncSelect(target){
 if(!select)return;
 select.querySelectorAll('option[data-qily-active-language]').forEach(function(o){if(o.value!==target)o.remove()});
 if(!Array.from(select.options).some(function(o){return o.value===target})){
  var current=d.createElement('option');current.value=target;current.textContent=label(target).split(' / ')[0];current.setAttribute('data-qily-active-language','true');
  select.insertBefore(current,select.querySelector('option[value="'+MORE+'"]'));
 }
 select.value=target;
}
async function apply(target){
  var run=++generation;
  controllers.forEach(function(controller){controller.abort()});controllers=[];
  if(target==='zh-CN'){restore();status.textContent='原文';syncSelect('zh-CN');control.removeAttribute('data-qily-translating');return}
  control.setAttribute('data-qily-translating','true');status.textContent='翻译中…';
  restore();
  try{
    var list=collect(),cache=readCache(target),groups=batches(list,target,cache),cursor=0,concurrency=2;
    async function worker(){
      while(cursor<groups.length){
        var index=cursor++,group=groups[index],data=await translateBatch(target,group);
        if(run!==generation)return;
        data.translations.forEach(function(text,translationIndex){
          var entry=group[translationIndex];entry.refs.forEach(function(part){part.record.parts[part.part]=text});cache.delete(entry.core);cache.set(entry.core,text);
        });
      }
    }
    var runners=[];for(var k=0;k<Math.min(concurrency,groups.length);k++)runners.push(worker());
    await Promise.all(runners);
    if(run!==generation)return;
    list.forEach(function(r){if(r.node&&r.node.isConnected)r.node.nodeValue=r.prefix+r.parts.join('')+r.suffix});
    saveCache(target,cache);activeLanguage=target;
    d.documentElement.setAttribute('data-qily-translation-language',target);
    d.documentElement.lang=target;syncSelect(target);fitNav();
    status.textContent=label(target);
  }catch(error){
    if(run!==generation)return;
    controllers.forEach(function(controller){controller.abort()});controllers=[];
    restore();status.textContent='翻译暂不可用';syncSelect('zh-CN');
  }finally{
    if(run===generation)control.removeAttribute('data-qily-translating');
  }
}
function closePanel(){if(!panel)return;panel.hidden=true;control.removeAttribute('data-more-languages-open');if(select.value===MORE)select.value=activeLanguage}
function openPanel(){panel.hidden=false;control.setAttribute('data-more-languages-open','true')}
function buildPanel(existing){
  var p=existing||d.createElement('div');
  p.className='qily-cn-language-more';p.hidden=true;p.setAttribute('role','dialog');p.setAttribute('aria-label','更多翻译语言');
  if(!p.querySelector('.qily-cn-language-more__grid')){
    var head=d.createElement('div');head.className='qily-cn-language-more__head';
    var title=d.createElement('strong');title.textContent='更多语言';
    var close=d.createElement('button');close.type='button';close.className='qily-cn-language-more__close';close.textContent='×';close.setAttribute('aria-label','关闭更多翻译语言');close.addEventListener('click',closePanel);
    head.appendChild(title);head.appendChild(close);
    var grid=d.createElement('div');grid.className='qily-cn-language-more__grid';
    LANGS.forEach(function(item){
      var b=d.createElement('button');b.type='button';b.className='qily-cn-language-more__item';b.textContent=item[1];
      b.addEventListener('click',function(){closePanel();apply(item[0])});
      grid.appendChild(b);
    });
    var note=d.createElement('p');note.className='qily-cn-language-more__note';note.textContent='站内翻译，不跳转第三方网页。';
    p.appendChild(head);p.appendChild(grid);p.appendChild(note);
  }
  return p;
}
function build(existing){
  var wrap=existing||d.createElement('div');
  wrap.id=CONTROL_ID;wrap.className='qily-cn-translate';wrap.setAttribute('data-qily-header-utility','translation');wrap.setAttribute('data-qily-translation-provider','qilylean-api');wrap.setAttribute('data-qily-translation-engine','youdao');wrap.setAttribute('translate','no');wrap.setAttribute('role','group');wrap.setAttribute('aria-label','网页翻译');
  var mark=wrap.querySelector('.qily-cn-translate__mark');
  if(!mark){mark=d.createElement('span');mark.className='qily-cn-translate__mark';mark.setAttribute('aria-hidden','true');mark.textContent='🌐';}
  select=wrap.querySelector('.qily-cn-translate__select');
  if(!select){
    select=d.createElement('select');select.className='qily-cn-translate__select';select.setAttribute('aria-label','选择网站语言');
    option(select,'zh-CN','中文简体');option(select,'zh-TW','中文繁体');option(select,'en','English');option(select,MORE,'其他');
  }
  select.value=activeLanguage;
  if(select.dataset.qilyCnTranslateBound!=='v1'){
    select.addEventListener('change',function(){if(select.value===MORE){openPanel();return}apply(select.value)});
    select.dataset.qilyCnTranslateBound='v1';
  }
  status=wrap.querySelector('.qily-cn-translate__provider');
  if(!status){status=d.createElement('span');status.className='qily-cn-translate__provider';status.textContent='站内翻译';}
  panel=buildPanel(wrap.querySelector('.qily-cn-language-more'));
  if(!existing){wrap.appendChild(mark);wrap.appendChild(select);wrap.appendChild(status);wrap.appendChild(panel);}
  else{
    if(!mark.parentNode)wrap.insertBefore(mark,wrap.firstChild);
    if(!select.parentNode)mark.insertAdjacentElement('afterend',select);
    if(!status.parentNode)select.insertAdjacentElement('afterend',status);
    if(!panel.parentNode)wrap.appendChild(panel);
  }
  return wrap;
}
function init(){
  var header=d.querySelector('header.site-header');if(!header)return;
  var inner=header.querySelector('.header-inner')||header,nav=inner.querySelector('nav.nav,nav[aria-label="主导航"]');
  var existing=inner.querySelector('#'+CONTROL_ID);
  Array.prototype.forEach.call(inner.querySelectorAll('[data-qily-header-utility="translation"]'),function(n){if(n!==existing)n.remove()});
  control=build(existing);
  var host=nav&&nav.closest('.qily-cn-nav-shell')||nav;
  if(host&&host.parentNode&&host.nextElementSibling!==control)host.insertAdjacentElement('afterend',control);
  else if(!host&&control.parentNode!==inner)inner.appendChild(control);
  d.addEventListener('pointerdown',function(e){if(panel&&!panel.hidden&&!control.contains(e.target))closePanel()});
  d.addEventListener('keydown',function(e){if(e.key==='Escape')closePanel()});
}
if(d.readyState==='loading')d.addEventListener('DOMContentLoaded',init,{once:true});else init();
})(document,window);

/* RETIRED-CI-MIGRATION-MARKERS | not executable:
 * QilyLean CN Domestic Web Translation V2
 * fanyi.baidu.com/transpage
 * w.location.href=translatedUrl(code)
 * QilyLean CN In-Page Translation V3
 * QilyLean CN In-Page Translation V4
 */
