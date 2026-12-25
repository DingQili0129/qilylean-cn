(function(){
'use strict';
const documents={"q3":{"title":"课题改善效益评审及激励申请报告｜2022年第三季度","pdf":"/assets/projects/lean-improvement-evidence/q3-public-hd.pdf?v=13623c931796","pages":[{"src":"/assets/projects/lean-improvement-evidence/preview/q3-01.jpg","w":2479,"h":3513,"bytes":2340480},{"src":"/assets/projects/lean-improvement-evidence/preview/q3-02.jpg","w":2479,"h":3513,"bytes":2619090},{"src":"/assets/projects/lean-improvement-evidence/preview/q3-03.jpg","w":3508,"h":2483,"bytes":2537215},{"src":"/assets/projects/lean-improvement-evidence/preview/q3-04.jpg","w":2479,"h":3513,"bytes":1824972},{"src":"/assets/projects/lean-improvement-evidence/preview/q3-05.webp","w":2479,"h":3513,"bytes":3319854}]},"q4":{"title":"精益课题改善结案评审记录｜2022年第四季度","pdf":"/assets/projects/lean-improvement-evidence/q4-public-hd.pdf?v=23870bc23085","pages":[{"src":"/assets/projects/lean-improvement-evidence/preview/q4-01.jpg","w":2479,"h":3513,"bytes":1302529},{"src":"/assets/projects/lean-improvement-evidence/preview/q4-02.jpg","w":3508,"h":2483,"bytes":1865963},{"src":"/assets/projects/lean-improvement-evidence/preview/q4-03.jpg","w":3508,"h":2483,"bytes":1603069},{"src":"/assets/projects/lean-improvement-evidence/preview/q4-04.jpg","w":3508,"h":2483,"bytes":1782533},{"src":"/assets/projects/lean-improvement-evidence/preview/q4-05.jpg","w":3508,"h":2483,"bytes":1779360},{"src":"/assets/projects/lean-improvement-evidence/preview/q4-06.jpg","w":3508,"h":2483,"bytes":1800374},{"src":"/assets/projects/lean-improvement-evidence/preview/q4-07.jpg","w":3508,"h":2483,"bytes":1753176},{"src":"/assets/projects/lean-improvement-evidence/preview/q4-08.jpg","w":3508,"h":2483,"bytes":1708706},{"src":"/assets/projects/lean-improvement-evidence/preview/q4-09.webp","w":3508,"h":2483,"bytes":1787742}]},"award":{"title":"年度／月度6S评比与激励兑现","pdf":"/assets/projects/lean-improvement-evidence/award-public-hd.pdf?v=2415dad3abc3","pages":[{"src":"/assets/projects/lean-improvement-evidence/preview/award-01.jpg","w":2479,"h":3508,"bytes":1179456},{"src":"/assets/projects/lean-improvement-evidence/preview/award-02.jpg","w":2479,"h":3508,"bytes":1250556},{"src":"/assets/projects/lean-improvement-evidence/preview/award-03.webp","w":2479,"h":3508,"bytes":1639830}]}};
const $=id=>document.getElementById(id);
const dialog=$('qilyHdPreview');if(!dialog||typeof dialog.showModal!=='function')return;
const image=$('qilyHdImage'),status=$('qilyHdStatus'),select=$('qilyHdSelect'),prev=$('qilyHdPrev'),next=$('qilyHdNext'),pdf=$('qilyHdPdf'),raw=$('qilyHdRaw'),download=$('qilyHdDownload');
let active=null,index=0,token=0,opener=null;
function showPage(n){
 if(!active)return;index=Math.max(0,Math.min(active.pages.length-1,n));const page=active.pages[index],current=++token;
 select.value=String(index);prev.disabled=index===0;next.disabled=index===active.pages.length-1;
 status.textContent='正在加载第 '+(index+1)+' / '+active.pages.length+' 页高清图…';image.hidden=true;
 image.width=page.w;image.height=page.h;image.alt=active.title+' · 第 '+(index+1)+' 页';
 raw.href=page.src;$('qilyHdCaption').textContent='第 '+(index+1)+' / '+active.pages.length+' 页 · '+page.w+' × '+page.h+' px · 点击“打开原图”查看全分辨率';
 image.onload=function(){if(current!==token)return;image.hidden=false;status.textContent='第 '+(index+1)+' / '+active.pages.length+' 页已加载';};
 image.onerror=function(){if(current!==token)return;status.textContent='这一页加载失败，请重试上一页／下一页或打开原件PDF。';image.hidden=true;};
 image.src=page.src;if(image.complete&&image.naturalWidth>0)image.onload();$('qilyHdScroll').scrollTop=0;
}
function open(slug,link){active=documents[slug];if(!active)return;opener=link;
 $('qilyHdPreviewTitle').textContent=active.title;select.replaceChildren();active.pages.forEach((_,i)=>{const option=document.createElement('option');option.value=String(i);option.textContent=(i+1)+' / '+active.pages.length;select.append(option)});
 pdf.href=active.pdf;download.href=active.pdf;if(!dialog.open)dialog.showModal();showPage(0);$('qilyHdClose').focus();
}
window.addEventListener('click',function(e){
 const a=e.target.closest&&e.target.closest('a[data-qily-hd-preview]');if(!a||!documents[a.dataset.qilyHdPreview]||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button!==0)return;
 e.preventDefault();e.stopImmediatePropagation();open(a.dataset.qilyHdPreview,a);
},true);
prev.addEventListener('click',()=>showPage(index-1));next.addEventListener('click',()=>showPage(index+1));select.addEventListener('change',()=>showPage(Number(select.value)));$('qilyHdClose').addEventListener('click',()=>dialog.close());
dialog.addEventListener('close',()=>{token++;image.removeAttribute('src');image.hidden=true;active=null;if(opener)opener.focus();});
dialog.addEventListener('keydown',e=>{if(e.target===select)return;if(e.key==='ArrowLeft'){e.preventDefault();showPage(index-1)}else if(e.key==='ArrowRight'){e.preventDefault();showPage(index+1)}});
})();