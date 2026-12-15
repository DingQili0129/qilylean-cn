# audit4
### splitSentences
```js
function splitSentences(t){
        var m = t.match(/[^。！？；…]+[。！？；…]*/g);
        return m ? m : [t];
      }
```
### subIndexFor
```js
function subIndexFor(ch){
        if (!audio.duration || !isFinite(audio.duration) || audio.duration <= 0) return 0;
        var p = Math.min(1, Math.max(0, audio.currentTime / audio.duration));
        var idx = 0;
        for (var k = 0; k < ch.sentences.length; k++){ if (p >= ch.cum[k]) idx = k; }
        return idx;
      }
```
### updateSubtitle
```js
function updateSubtitle(force){
        var ch = CHAPTERS[current];
        var idx = subIndexFor(ch);
        if (!force && idx === lastSubIdx) return;
        lastSubIdx = idx;
        var cur = document.getElementById('qilyLecSubCur');
        var nxt = document.getElementById('qilyLecSubNext');
        if (!cur || !nxt) return;
        cur.textContent = ch.sentences[idx] || '';
        var nextTxt = ch.sentences[idx + 1];
        nxt.textContent = nextTxt ? nextTxt : (current < CHAPTERS.length - 1 ? '本段完 · 将自动接下一段' : '本段完 · 全文结束');
        var card = document.getElementById('qilyLecCh-' + current);
        if (card){
          var spans = card.querySelectorAll('.lec-sen');
          for (var j = 0; j < spans.length; j++) spans[j].classList.toggle('on', j === idx);
        }
        lecHighlightArticleSentence(current, idx);
      }
```
### jumpToCard
```js
function jumpToCard(){
          var card = document.getElementById('qilyLecCh-' + current);
          if (!card) return;
          card.scrollIntoView({behavior: 'smooth', block: 'center'});
          card.classList.add('sub-flash');
          setTimeout(function(){ card.classList.remove('sub-flash'); }, 1400);
        }
```
### followLabel
```js
function followLabel(){
        var b = document.getElementById('qilyLecFollowBtn');
        if (!b) return;
        b.setAttribute('aria-pressed', followOn ? 'true' : 'false');
        b.textContent = followOn ? '跟随原文：开' : '跟随原文：关';
      }
```
### scrollToArticle
```js
function scrollToArticle(i){
        if (!followOn || followSuspended) return;
        var sel = CHAPTER_ANCHORS[i];
        var el = sel ? document.querySelector(sel) : null;
        if (!el) return;
        if (followTarget && followTarget !== el) followTarget.classList.remove('lec-follow');
        followTarget = el;
        el.classList.add('lec-follow');
        var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
        el.scrollIntoView({behavior: reduce ? 'auto' : 'smooth', block: 'start'});
      }
```
### followChapter
```js
function followChapter(i, playing){
        followSuspended = false;
        if (playing) scrollToArticle(i);
      }
```
### lecHighlightArticleSentence
```js
function lecHighlightArticleSentence(chIdx, senIdx){
        var span = lecArticleSpanFor(chIdx, senIdx);
        if (lecLastArtSpan && lecLastArtSpan !== span) lecLastArtSpan.classList.remove('on');
        lecLastArtSpan = span;
        if (!span) return;
        span.classList.add('on');
        if (followOn && !followSuspended){
          var r = span.getBoundingClientRect();
          if (r.top < 80 || r.bottom > window.innerHeight - 320){
            span.scrollIntoView({behavior: 'smooth', block: 'center'});
          }
        }
      }
```
lecClearArticleHighlight NOT FOUND
lecBuildArticleSentences NOT FOUND
## CHAPTERS head

var CHAPTERS = [
        { step:"开场", title:"开场：课题与讲法", src:"/assets/public-media/qilylean/daily/assets/audio/2026-12-08/full00.mp3.b64?v=fe340c0b49e3",
          text:"大家好，我是丁启利。今天我们一起学习，课题叫《企业经营管理：让体系回归经营，让组织创造价值》。体系不是挂在墙上的文件，组织不是画在纸上的架构，体系和组织最终都要变成经营成果。这堂课，我们就顺着这个思路，从管理评审讲起，走完组织架构、岗位职责、契约精神、执行力、数据真实性、精益协同、五M二E、成本、数字化、双体系、学习型组织，最后回到结语，把关键的地方从头到尾讲清楚。",
          deliverable:"本段要点：课题是让体系回归经营、让组织创造价值，从管理评审讲起，走完十二节加结语。" },
        { step:"前言·双体系", title:"ISO 9001 与 ISO 14001 是经营管理的基础", src:"/assets/public-media/qilylean/daily/assets/audio/2026-12-08/full01.mp3.b64?v=6193591adfd9",
          text:"先讲前言。什么叫体系？体系，就是相互关联、相互作用的一组要素，为着一个目标组织起来。对企业来说，体系不是一堆文件，也不是墙上那张证书，而是企业真实运转的那套方式：组织架构、业务流程、管理机制、职能分工，围着经营目标转。文件只是体系的载体，证书只是外部的证明；体系本身，是企业活生生的运转逻辑。先从 ISO九千零壹质量管理体系和 ISO一万四千零壹环境管理体系讲起，这两个体系，英文简称一个叫 QMS，一个叫 EMS，是制造企业规范经营管理、保障产品品质、履行环境责任、实现可持续发展的重要管理基础。汽车零部件制造企业，还要结合 IATF 一六九四九 汽车行业质量管理体系的相关要求，进一步强化全过程质量管理能力。体系不是摆设，是经营管理的基础。",
          deliverable:"本段要点：ISO 9001 加 ISO 14001 是基础，汽车零部件还要加 IATF 16949。" },
        { step:"前言·全面检阅", title:"管理评审是组织能力的全面检阅", src:"/assets/public-media/qilylean/daily/assets/audio/2026-12-08/full02.mp3.b64?v=4ca8e728cc56",
          text:"年度管理评审，不仅是对体系运行有效性的评价，更是对企业组织能力与经营管理水平的一次全面检阅。评审要看的，不只是质量、环境目标达成和合规情况，还要看数据真实性、岗位职责、部门协同、管理责任心、标准化执行、成本控制、数字化建设这些方面的持续改善空间。如何将管理体系转化为组织能力，将组织能力转化为经营成果，是全体管理人员需要共同思考的重要课题。",
          deliverable:"本段要点：管理评审不只评体系，更是检阅组织能力；课题是体系变能力、能力变成果。" },
        { step:"管理评审不是应付审核", title:"管理评审不是应付审核，也不是晒成绩", src:"/assets/public-media/qilylean/daily/assets/audio/2026-12-08/full03.mp3.b64?v=80dfb93f982f",
          text:"管理评审的本质：批评与自我批评。管理评审不是为了应付体系审核，也不是为了展示各部门的工作成绩，而是通过客观评价，识别经营管理过程中的不足，明确下一阶段的改善方向。供应商来料质量、生产计划达成率、产品准时交付率、账物卡一致率这些指标出现阶段性异常，既需要及时纠正，更需要从管理机制层面深入分析原因。",
          deliverable:"本段要点：管理评审是找不足、定方向，指标异常要从机制层面找原因。" },
        { step:"成绩与问题", title:"成绩值得肯定，问题更有改善价值", src:"/assets/public-media/qilylean/daily/assets/audio/2026-12-08/full04.mp3.b64?v=5f5af7b3c3b6",
          text:"各级管理人员，要以开放、务实的态度开展批评与自我批评，不回避问题，不掩盖问题，不推诿责任。评价一个部门的管理能力，不仅要看它取得了多少成绩，更要看它是否具备主动发现问题、解决问题、防止问题重复发生的能力。成绩值得肯定，问题更具有改善价值。这句话要记下来。",
          deliverable:"本段要点：评部门看发现问题、解决问题、防重复的能力；问题比成绩更有改善价值。" },
        { step:"架构图回答六个问题", title:"架构图不是部门排列，是战略与责任的体现", src:"/assets/public-media/qilylean/daily/assets/audio/2026-12-08/full05.mp3.b64?v=1f665724b6ba",
          text:"企业组织架构是经营管理的基础。企业组织架构图并不是简单的部门排列、岗位设置及上下级关系展示，而是企业经营战略、职能分工、管理权限、责任体系和资源配置方式的具体体现。一张科学、合理的组织架构图，要能清晰回答六个问题：企业需要具备哪些核心经营职能？各职能部门承担什么管理责任？各级管理人员具备怎样的决策权限？部门之间如何开展业务协同？跨部门异常及改善项目由谁组织推动？最终管理成果
## cum build contexts
#s06', '#s07', '#s07', '#s07', '#s07', '#s08', '#s08', '#s08', '#s09', '#s09', '#s10', '#s10', '#s11', '#s11', '#s11', '#s12', '#s12', '#s13', '#s13', '#s13']; var audio = document.getElementById('qilyLecAudio');        var current = 0, speed = 1, pitch = 0;        /* ---- subtitles: sentence split (char-weighted) + sync ---- */       var lastRate = null, lastSubIdx = -1;       function splitSentences(t){         var m = t.match(/[^。！？；…]+[。！？；…]*/g);         return m ? m : [t];       }       CHAPTERS.forEach(function(ch){         ch.sentences = splitSentences(ch.text);         var total = 0, cum = [0];         ch.sentences.forEach(function(s){ total += s.length; cum.push(total); });         ch.cum = cum.map(function(v){ return total ? v / total : 0; });       });       function subIndexFor(ch){         if (!audio.duration || !isFinite(audio.duration) || audio.duration <= 0) return 0;         var p = Math.min(1, Math.max(0, audio.currentTime / audio.duration));         var idx = 0;         for (var k = 0; k < ch.sentences.length; k++){ if (p >= ch.cum[k]) idx = k; }         return idx;       }       function updateSubtitle(force){         var ch = CHAPTERS[current];         var idx
---
'#s11', '#s11', '#s12', '#s12', '#s13', '#s13', '#s13']; var audio = document.getElementById('qilyLecAudio');        var current = 0, speed = 1, pitch = 0;        /* ---- subtitles: sentence split (char-weighted) + sync ---- */       var lastRate = null, lastSubIdx = -1;       function splitSentences(t){         var m = t.match(/[^。！？；…]+[。！？；…]*/g);         return m ? m : [t];       }       CHAPTERS.forEach(function(ch){         ch.sentences = splitSentences(ch.text);         var total = 0, cum = [0];         ch.sentences.forEach(function(s){ total += s.length; cum.push(total); });         ch.cum = cum.map(function(v){ return total ? v / total : 0; });       });       function subIndexFor(ch){         if (!audio.duration || !isFinite(audio.duration) || audio.duration <= 0) return 0;         var p = Math.min(1, Math.max(0, audio.currentTime / audio.duration));         var idx = 0;         for (var k = 0; k < ch.sentences.length; k++){ if (p >= ch.cum[k]) idx = k; }         return idx;       }       function updateSubtitle(force){         var ch = CHAPTERS[current];         var idx = subIndexFor(ch);         if (!force && idx === lastSubIdx) return;         lastSubIdx = idx;        
---
 return m ? m : [t];       }       CHAPTERS.forEach(function(ch){         ch.sentences = splitSentences(ch.text);         var total = 0, cum = [0];         ch.sentences.forEach(function(s){ total += s.length; cum.push(total); });         ch.cum = cum.map(function(v){ return total ? v / total : 0; });       });       function subIndexFor(ch){         if (!audio.duration || !isFinite(audio.duration) || audio.duration <= 0) return 0;         var p = Math.min(1, Math.max(0, audio.currentTime / audio.duration));         var idx = 0;         for (var k = 0; k < ch.sentences.length; k++){ if (p >= ch.cum[k]) idx = k; }         return idx;       }       function updateSubtitle(force){         var ch = CHAPTERS[current];         var idx = subIndexFor(ch);         if (!force && idx === lastSubIdx) return;         lastSubIdx = idx;         var cur = document.getElementById('qilyLecSubCur');         var nxt = document.getElementById('qilyLecSubNext');         if (!cur || !nxt) return;         cur.textContent = ch.sentences[idx] || '';         var nextTxt = ch.sentences[idx + 1];         nxt.textContent = nextTxt ? nextTxt : (current < CHAPTERS.length - 1 ? '本段完 · 将自动接下一段' : '本段完 · 全文结束');     
---
## follow button handler
evel sync only:          the lecture is a re-teaching, not a verbatim reading, so sentences          have no one-to-one article anchor. A manual scroll suspends the          follow for the current chapter only; the next chapter resumes it.          The toggle is remembered per browser. */       var followOn = true, followSuspended = false, followTarget = null;       try{ if (localStorage.getItem('qilyLecFollow') === '0') followOn = false; }catch(e){}       function followLabel(){         var b = document.getElementById('qilyLecFollowBtn');         if (!b) return;         b.setAttribute('aria-pressed', followOn ? 'true' : 'false');         b.textContent = followOn ? '跟随原文：开' : '跟随原文：关';       }       function scrollToArticle(i){         if (!followOn || followSuspended) return;         var sel = CHAPTER_ANCHORS[i];         var el = sel ? document.querySelector(sel) : null;         if (!el) return;         if (followTarget && followTarget !== el) followTarget.classList.remove('lec-follow');         followTarget = el;         el.classList.add('lec-follow');         var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;         el.scrollIntoView({behavior: reduce ? 'auto' : 'smooth', block: 'start'});       }       function followChapter(i, p
---
e anchor. A manual scroll suspends the          follow for the current chapter only; the next chapter resumes it.          The toggle is remembered per browser. */       var followOn = true, followSuspended = false, followTarget = null;       try{ if (localStorage.getItem('qilyLecFollow') === '0') followOn = false; }catch(e){}       function followLabel(){         var b = document.getElementById('qilyLecFollowBtn');         if (!b) return;         b.setAttribute('aria-pressed', followOn ? 'true' : 'false');         b.textContent = followOn ? '跟随原文：开' : '跟随原文：关';       }       function scrollToArticle(i){         if (!followOn || followSuspended) return;         var sel = CHAPTER_ANCHORS[i];         var el = sel ? document.querySelector(sel) : null;         if (!el) return;         if (followTarget && followTarget !== el) followTarget.classList.remove('lec-follow');         followTarget = el;         el.classList.add('lec-follow');         var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;         el.scrollIntoView({behavior: reduce ? 'auto' : 'smooth', block: 'start'});       }       function followChapter(i, playing){         followSuspended = false;         if (playing) scrollToArticle(i);       }       ['wheel', 'touchmove'].forEac
---
lock: 'start'});       }       function followChapter(i, playing){         followSuspended = false;         if (playing) scrollToArticle(i);       }       ['wheel', 'touchmove'].forEach(function(ev){         window.addEventListener(ev, function(){           if (!audio.paused) followSuspended = true;         }, {passive: true});       });       (function(){         var b = document.getElementById('qilyLecFollowBtn');         if (!b) return;         followLabel();         b.addEventListener('click', function(){           followOn = !followOn;           try{ localStorage.setItem('qilyLecFollow', followOn ? '1' : '0'); }catch(e){}           followLabel();           if (!followOn && followTarget) followTarget.classList.remove('lec-follow');           if (followOn && !audio.paused){ followSuspended = false; scrollToArticle(current); }         });       })();         /* ---- v2.6.0 article sentence sync: highlight the sentence being spoken          in the ORIGINAL article text, so the class can follow from the article          alone while the player is collapsed. The lecture re-teaches rather than          reading verbatim, so each lecture sentence is matched to the article          sentence in the same section with the longest shared run of characters          (longest common substring
---
h(function(ev){         window.addEventListener(ev, function(){           if (!audio.paused) followSuspended = true;         }, {passive: true});       });       (function(){         var b = document.getElementById('qilyLecFollowBtn');         if (!b) return;         followLabel();         b.addEventListener('click', function(){           followOn = !followOn;           try{ localStorage.setItem('qilyLecFollow', followOn ? '1' : '0'); }catch(e){}           followLabel();           if (!followOn && followTarget) followTarget.classList.remove('lec-follow');           if (followOn && !audio.paused){ followSuspended = false; scrollToArticle(current); }         });       })();         /* ---- v2.6.0 article sentence sync: highlight the sentence being spoken          in the ORIGINAL article text, so the class can follow from the article          alone while the player is collapsed. The lecture re-teaches rather than          reading verbatim, so each lecture sentence is matched to the article          sentence in the same section with the longest shared run of characters          (longest common substring); a match needs >= 8 shared characters, else          no article highlight for that sentence (subtitle + chapter card still          highlight). Sentence spans are built once at load;
---
## sub click handler
udio.currentTime / audio.duration));         var idx = 0;         for (var k = 0; k < ch.sentences.length; k++){ if (p >= ch.cum[k]) idx = k; }         return idx;       }       function updateSubtitle(force){         var ch = CHAPTERS[current];         var idx = subIndexFor(ch);         if (!force && idx === lastSubIdx) return;         lastSubIdx = idx;         var cur = document.getElementById('qilyLecSubCur');         var nxt = document.getElementById('qilyLecSubNext');         if (!cur || !nxt) return;         cur.textContent = ch.sentences[idx] || '';         var nextTxt = ch.sentences[idx + 1];         nxt.textContent = nextTxt ? nextTxt : (current < CHAPTERS.length - 1 ? '本段完 · 将自动接下一段' : '本段完 · 全文结束');         var card = document.getElementById('qilyLecCh-' + current);         if (card){           var spans = card.querySelectorAll('.lec-sen');           for (var j = 0; j < spans.length; j++) spans[j].classList.toggle('on', j === idx);         }         lecHighlightArticleSentence(current, idx);       }       /* play() can reject when called outside a user gesture (iOS Safari):          surface it honestly instead of failing silently. */       function safePlay(){         var p;         try{ p = audio.play(); }catch(err){ p = null; }         if (p && p.catch) p.catch(funct
---
      for (var k = 0; k < ch.sentences.length; k++){ if (p >= ch.cum[k]) idx = k; }         return idx;       }       function updateSubtitle(force){         var ch = CHAPTERS[current];         var idx = subIndexFor(ch);         if (!force && idx === lastSubIdx) return;         lastSubIdx = idx;         var cur = document.getElementById('qilyLecSubCur');         var nxt = document.getElementById('qilyLecSubNext');         if (!cur || !nxt) return;         cur.textContent = ch.sentences[idx] || '';         var nextTxt = ch.sentences[idx + 1];         nxt.textContent = nextTxt ? nextTxt : (current < CHAPTERS.length - 1 ? '本段完 · 将自动接下一段' : '本段完 · 全文结束');         var card = document.getElementById('qilyLecCh-' + current);         if (card){           var spans = card.querySelectorAll('.lec-sen');           for (var j = 0; j < spans.length; j++) spans[j].classList.toggle('on', j === idx);         }         lecHighlightArticleSentence(current, idx);       }       /* play() can reject when called outside a user gesture (iOS Safari):          surface it honestly instead of failing silently. */       function safePlay(){         var p;         try{ p = audio.play(); }catch(err){ p = null; }         if (p && p.catch) p.catch(function(){           setPlayUI(false);           document.getEle
---
ydown', function(e){         if (e.key === 'Enter' || e.key === ' '){ e.preventDefault(); setCollapsed(false, true); }       });       try{         if (localStorage.getItem('qilyLecCollapsed') !== '0'){ setCollapsed(true, false); }       }catch(e){}        /* ---- subtitle click: jump to the matching chapter card in the article ---- */       (function(){         var sub = document.getElementById('qilyLecSub');         if (!sub) return;         function jumpToCard(){           var card = document.getElementById('qilyLecCh-' + current);           if (!card) return;           card.scrollIntoView({behavior: 'smooth', block: 'center'});           card.classList.add('sub-flash');           setTimeout(function(){ card.classList.remove('sub-flash'); }, 1400);         }         sub.addEventListener('click', jumpToCard);         sub.addEventListener('keydown', function(e){           if (e.key === 'Enter' || e.key === ' '){ e.preventDefault(); jumpToCard(); }         });       })();        /* ---- v2.4 follow-the-article: scroll the original text in sync ----          While the lecture plays, the matching original section scrolls into          view and gets a light-gold background (kept for the whole chapter,          moving to the next section when the chapter changes), so the reader      
---
## audio srcs in page
count 39
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full00.mp3.b64?v=fe340c0b49e3
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full01.mp3.b64?v=6193591adfd9
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full02.mp3.b64?v=4ca8e728cc56
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full03.mp3.b64?v=80dfb93f982f
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full04.mp3.b64?v=5f5af7b3c3b6
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full05.mp3.b64?v=1f665724b6ba
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full06.mp3.b64?v=058fc864aa16
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full07.mp3.b64?v=3208de93a48e
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full08.mp3.b64?v=55c1ae945e49
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full09.mp3.b64?v=1bd0c0999abd
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full10.mp3.b64?v=da4024d83e35
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full11.mp3.b64?v=15d11679e9bb
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full12.mp3.b64?v=e737937b1f18
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full13.mp3.b64?v=58614ced689f
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full14.mp3.b64?v=9586c85fe7e4
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full15.mp3.b64?v=d54d9d6cf5e7
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full16.mp3.b64?v=a2f7055097fe
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full17.mp3.b64?v=46b784002c86
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full18.mp3.b64?v=8b5978912a4f
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full19.mp3.b64?v=b0b106f18027
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full20.mp3.b64?v=e0834c8b08f4
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full21.mp3.b64?v=074f29071029
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full22.mp3.b64?v=64651647012f
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full23.mp3.b64?v=f5a549a2d28b
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full24.mp3.b64?v=c971868a8d4c
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full25.mp3.b64?v=103b0f0291a2
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full26.mp3.b64?v=3c72d3112b0f
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full27.mp3.b64?v=19507e62fb41
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full28.mp3.b64?v=3c8a04dbe0cf
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full29.mp3.b64?v=b4f5f57ef8cb
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full30.mp3.b64?v=01757eb3cbb1
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full31.mp3.b64?v=f0e79c1f976f
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full32.mp3.b64?v=2c5029f3913a
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full33.mp3.b64?v=a23a8db30388
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full34.mp3.b64?v=90615d1681e9
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full35.mp3.b64?v=9f520cfbedd9
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full36.mp3.b64?v=d15b537bc836
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full37.mp3.b64?v=f78dc956753e
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full38.mp3.b64?v=2b71c661a7c9
## existing durations
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full00.mp3.b64?v=fe340c0b49e3 40.54
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full01.mp3.b64?v=6193591adfd9 69.10
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full02.mp3.b64?v=4ca8e728cc56 36.82
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full03.mp3.b64?v=80dfb93f982f 33.98
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full04.mp3.b64?v=5f5af7b3c3b6 27.62
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full05.mp3.b64?v=1f665724b6ba 41.66
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full06.mp3.b64?v=058fc864aa16 29.09
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full07.mp3.b64?v=3208de93a48e 48.96
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full08.mp3.b64?v=55c1ae945e49 279.02
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full09.mp3.b64?v=1bd0c0999abd 30.53
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full10.mp3.b64?v=da4024d83e35 37.97
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full11.mp3.b64?v=15d11679e9bb 37.58
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full12.mp3.b64?v=e737937b1f18 31.73
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full13.mp3.b64?v=58614ced689f 38.62
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full14.mp3.b64?v=9586c85fe7e4 31.13
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full15.mp3.b64?v=d54d9d6cf5e7 27.50
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full16.mp3.b64?v=a2f7055097fe 37.42
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full17.mp3.b64?v=46b784002c86 20.69
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full18.mp3.b64?v=8b5978912a4f 34.42
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full19.mp3.b64?v=b0b106f18027 36.02
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full20.mp3.b64?v=e0834c8b08f4 57.89
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full21.mp3.b64?v=074f29071029 43.49
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full22.mp3.b64?v=64651647012f 30.86
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full23.mp3.b64?v=f5a549a2d28b 44.30
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full24.mp3.b64?v=c971868a8d4c 174.89
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full25.mp3.b64?v=103b0f0291a2 34.10
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full26.mp3.b64?v=3c72d3112b0f 42.58
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full27.mp3.b64?v=19507e62fb41 37.73
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full28.mp3.b64?v=3c8a04dbe0cf 48.86
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full29.mp3.b64?v=b4f5f57ef8cb 27.53
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full30.mp3.b64?v=01757eb3cbb1 44.54
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full31.mp3.b64?v=f0e79c1f976f 31.18
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full32.mp3.b64?v=2c5029f3913a 24.02
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full33.mp3.b64?v=a23a8db30388 32.50
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full34.mp3.b64?v=90615d1681e9 24.86
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full35.mp3.b64?v=9f520cfbedd9 43.25
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full36.mp3.b64?v=d15b537bc836 23.69
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full37.mp3.b64?v=f78dc956753e 29.98
- /assets/public-media/qilylean/daily/assets/audio/2026-12-08/full38.mp3.b64?v=2b71c661a7c9 28.82
total 1795.46 sec 29.92 min
## relay
- full07 parts=2 b64len=1374172 sha_b64=10485781428b1b83015e997d42616cb26f67089ce83cada937c50949d866da8b sha_mp3=6acb460bacbdbdc9aad74ff80127e4e6b1b4266e54a5d34b194ab1f88f26cf00 exp=10485781428b1b83015e997d42616cb26f67089ce83cada937c50949d866da8b match_b64=True match_mp3=False dur=63.14 head=b'SUQzAwAAAAEbWkdFT0IAAEnPAAAAYXBwbGljYXRpb24vYzJwYQBjMnBhAGMy'
- full07b parts=2 b64len=1367004 sha_b64=a8eece1e5638575cb5255e6aa6cf55afd3afd5aeb8401c0cf009a9ac73b90ae9 sha_mp3=1c4ac038c90a0f3f008fc823ef7fa65f96e8142b6e0981817605a02af2facf70 exp=a8eece1e5638575cb5255e6aa6cf55afd3afd5aeb8401c0cf009a9ac73b90ae9 match_b64=True match_mp3=False dur=62.81 head=b'SUQzAwAAAAEbWkdFT0IAAEnPAAAAYXBwbGljYXRpb24vYzJwYQBjMnBhAGMy'
- full08 parts=7 b64len=5872092 sha_b64=b72cdd655d14bc8e836402cd04cf5c422ef82411d9d59a8240c89965f9cdac6b sha_mp3=a9f9a08b75129c5b5ccad7f8e463587ac9072bc19a3a683c177d5c2bae2a072b exp=b72cdd655d14bc8e836402cd04cf5c422ef82411d9d59a8240c89965f9cdac6b match_b64=True match_mp3=False dur=273.98 head=b'SUQzAwAAAAEbWkdFT0IAAEnPAAAAYXBwbGljYXRpb24vYzJwYQBjMnBhAGMy'
- full21 parts=2 b64len=1274844 sha_b64=3b1ad7c65cf5e61f4f3d2a5414f7aed00fd3b8fbeaec09065acea124059d6a4e sha_mp3=cd4c2a58066b94d880140b607b6376d85aa175886450de92b1194041cb5ea7ec exp=3b1ad7c65cf5e61f4f3d2a5414f7aed00fd3b8fbeaec09065acea124059d6a4e match_b64=True match_mp3=False dur=58.49 head=b'SUQzAwAAAAEbWkdFT0IAAEnPAAAAYXBwbGljYXRpb24vYzJwYQBjMnBhAGMy'
## intro total contexts
ia-hidden="true" focusable="false"><path d="M3 13v-1a9 9 0 0 1 18 0v1"></path><rect x="3" y="12" width="4" height="8" rx="2"></rect><rect x="17" y="12" width="4" height="8" rx="2"></rect></svg>语音讲课 · 全文三十九段，约 30 分钟</a></p></div></section><nav aria-label="本期目录" class="lean-brief-toc module-inner"><a href="#s00">前言</a><a href="#s01">01｜管理评审的本质：批评与自我批评</a><a href="#s02">02｜企业组织架构是经营管理的基础</a><a href="
opy"><div class="module-heading"><h2 id="qilyLectureTitle">讲课音频 · 全文重讲版</h2></div>
<p class="qily-lecture-intro">本篇简报配有全文讲课音频：从管理评审讲起，依次走完组织架构、岗位职责、契约精神、执行力、数据真实性、精益协同、5M2E、成本、数字化、双体系、学习型组织和结语，从头到尾讲一遍全文，抓重点讲，不照着原文念。全文三十九段，约 30 分钟，3 号声音录制，全程中文讲，英文词按英文读、英文字母按字母读。点任意一段可单独收听，播完自动接下一段；用底部播放器可以控制播放、进度、语速和音调。语速调节不改变音调；调音调时播放速度会随之微变。播放时播放器里会同步显示字幕，当前一句在上、下一句在下，点字幕可以定位到原文段落。播放时原文也会跟着讲课自动滚动到正在讲的那一段，正在讲的那一段会
