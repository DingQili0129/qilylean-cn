(function(){
'use strict';
/* QILY-KNOWLEDGE-ASSET-2.0
 * 目的：不改变历史精选简报模板，在既有页面上补足“工具应用场景→案例→指标→关联知识”的工程闭环。
 * 原则：可视化遵循QilyLean VI；案例统一标注为教学推演，避免与职业项目／客户项目证据混淆。
 */
var VERSION='20261127-knowledge-asset-2-0-v3';
var article=document.querySelector('article.post');
if(!article||article.getAttribute('data-qily-knowledge-asset')===VERSION)return;
article.setAttribute('data-qily-knowledge-asset',VERSION);

function clean(value){return String(value||'').replace(/\s+/g,' ').trim();}
function upper(value){return clean(value).toUpperCase();}

var TOOL_CASES=[
  {keys:['VSM','价值流'],code:'VSM',caseText:'某装配流程实际增值加工约35分钟，但从领料到完工的LT达到2.4天。团队用VSM把WIP、等待和信息触发点拉到同一张图，先在一个产品族Pilot压缩两处批量等待，再用同口径LT与WIP确认效果。',metrics:['LT','WIP','PCE']},
  {keys:['ECRS'],code:'ECRS',caseText:'某人工装配工位存在重复取放、转身和二次确认。动作分解后先取消无必要检查、合并取放、重排物料位置，CT由38秒降至32秒；连续多班复测确认后再更新标准作业。',metrics:['CT','动作数','线平衡']},
  {keys:['SMED','快速换模','快速换型'],code:'SMED',caseText:'某设备换型原需90分钟。团队录像拆解后把备料、治具预调和参数准备转为外部作业，并对内部作业并行化，Pilot换型降至55分钟；同时核对首件合格与安全条件，避免只追时间。',metrics:['C/O','FPY','停机时间']},
  {keys:['OEE'],code:'OEE',caseText:'某自动化线可动率88%、性能效率92%、质量率98%，OEE约79.3%。团队没有笼统要求“提升OEE”，而是先用停机柏拉图锁定换型和短停，再分别验证可动率及节拍损失。',metrics:['Availability','Performance','Quality']},
  {keys:['标准工时','STANDARD TIME'],code:'Standard Time',caseText:'某产品排产长期依赖经验产能。IE按稳定作业循环测时、剔除异常、确认评比与宽放口径后建立标准工时，并用现场实绩交叉验证，再同步用于人力配置、排产与成本核算。',metrics:['标准工时','UPPH','产能']},
  {keys:['线平衡','LINE BALANCE','UPPH'],code:'UPPH',caseText:'某线客户TT为36秒，瓶颈工位CT为42秒，其他工位大量等待。团队用工序负荷图重新组合动作并移动可转移作业，Pilot后瓶颈CT降至约34.5秒，再用UPPH和在制变化验证整线收益。',metrics:['TT','CT','UPPH']},
  {keys:['PDCA'],code:'PDCA',caseText:'某工序不良率连续三周约3.2%。团队先锁定缺陷层别和基线，在P阶段验证主因，D阶段只在一条线试行参数与防错措施，C阶段连续多班复测至约1.4%，A阶段再更新控制文件并横向展开。',metrics:['不良率','FPY','关闭率']},
  {keys:['5WHY','5 WHY','五问'],code:'5Why',caseText:'某端子压接不良反复发生，现场最初归因“员工操作”。逐层追问并核对点检记录后发现压接高度漂移来自量具校验与参数确认缺口，措施因此从人员提醒转为校验、参数锁定与首件确认。',metrics:['缺陷率','参数漂移','再发率']},
  {keys:['PFMEA','FMEA'],code:'PFMEA',caseText:'某新产品试产出现连接器错插风险。团队把失效模式、后果、原因与现有预防/探测控制逐项核对，按适用FMEA规则确定优先级，新增结构防错与验证证据后再重新评价风险。',metrics:['AP/RPN','控制有效性','再评价']},
  {keys:['KANBAN','看板'],code:'Kanban',caseText:'某线边物料以“大批量补满”为习惯，WIP与缺料同时存在。团队按消耗速度、补货周期和容器容量设定看板数量，在单一区域试运行后以缺料次数、WIP与补货响应验证参数。',metrics:['WIP','缺料次数','补货周期']},
  {keys:['POKA-YOKE','POKAYOKE','防错'],code:'Poka-Yoke',caseText:'某相似连接器偶发错插，单纯培训仍有再发。团队在治具与接口上增加方向/型号互锁，并把防错有效性纳入开线点检；连续生产验证无误装后再固化到PFMEA与Control Plan。',metrics:['错装率','FPY','再发率']},
  {keys:['GANTT','甘特'],code:'Gantt',caseText:'某自动化项目任务很多但节点失控。团队把“跟进设备”拆成设计冻结、FAT、到厂、SAT、Pilot、验收等里程碑，为每个节点绑定责任人、前置条件和证据，周会只处理偏差和风险。',metrics:['里程碑达成率','延期天数','关闭率']},
  {keys:['RACI'],code:'RACI',caseText:'某跨部门试运行项目曾出现“大家都参与、没人最终拍板”。重新按交付包设置唯一A、明确R/C/I，并把安全、节拍、质量、文件等放行证据绑定到里程碑后，异常升级和验收责任变得可追溯。',metrics:['里程碑','责任闭环','验收证据']},
  {keys:['PILOT','试点','试运行'],code:'Pilot',caseText:'某线体改善方案先在一个班次、一个产品族运行，预设CT、FPY、WIP和安全红线；连续达到目标且无副作用后才扩大范围，未达标则回退并修正方案，避免一次性全线铺开。',metrics:['CT','FPY','WIP']},
  {keys:['DFMA'],code:'DFMA',caseText:'某家电产品在设计评审中用 DFMA 发现：外壳用 4 颗不同规格螺钉固定，装配需换 3 次工具；改为 2 颗同规格卡扣加 1 颗螺钉后，装配时间缩短 40%，零件种类减少，售后拆装也更方便。',metrics:['零件数','装配时间','制造成本']},
  {keys:['价值分析','VALUE ANALYSIS'],code:'VA',caseText:'某开关产品价值分析发现：装饰性金属圈占成本 12%，但用户并不看重；改用注塑件并保留功能后，单件成本下降约 10%，外观与手感验收通过。',metrics:['功能成本','必要功能','单件成本']},
  {keys:['价值工程','VALUE ENGINEERING'],code:'VE',caseText:'某新产品开发中用价值工程设定目标成本：团队把功能分解到零件级，发现某结构件可用标准件替代定制件，功能不变，模具费省去，开发周期缩短两周。',metrics:['目标成本','功能','开发周期']},
  {keys:['BOM优化','BOM OPTIMIZATION'],code:'BOM-OPT',caseText:'某产品 BOM 优化发现：同类螺钉有 7 种规格，实际可统一为 2 种；合并后采购批量增大、单价下降，线边备料与错装风险同步降低。',metrics:['零件种类','采购批量','错装风险']},
  {keys:['零部件标准化','PARTS STANDARDIZATION'],code:'PART-STD',caseText:'某企业推行零部件标准化：把常用连接器从 23 种收敛到 6 种标准件，新产品设计直接选用，采购周期缩短，备件库存下降约三成。',metrics:['标准件占比','采购周期','备件库存']},
  {keys:['工装夹具','FIXTURE'],code:'FIXTURE',caseText:'某装配线新夹具把定位时间从每件 30 秒降到 8 秒：定位销与防错槽一次到位，操作员不再凭手感调整，首件合格率明显提升。',metrics:['定位时间','首件合格率','调试返工']},
  {keys:['自动化','AUTOMATION'],code:'AUTOMATION',caseText:'某工序上自动化前先做标准化：来料公差与定位方式统一后，自动上下料一次成功率从 70% 提升到 98%，再无频繁停机调机。',metrics:['一次成功率','停机','投入产出']},
  {keys:['可靠性验证','RELIABILITY'],code:'RELIABILITY',caseText:'某开关做可靠性验证：高温高湿试验中发现触点氧化导致接触不良，团队改进触点材料并再验证通过，避免批量客诉。',metrics:['失效模式','再验证','放行证据']},
  {keys:['设计反馈','DESIGN FEEDBACK'],code:'DESIGN-FEEDBACK',caseText:'某产品售后反馈装配干涉频发：问题定位到某支架尺寸链，设计更改后干涉消失，该尺寸链检查项纳入新品评审清单。',metrics:['复发率','设计更改','检查清单']},
  {keys:['数智化','DIGITALIZATION'],code:'DIGITALIZATION',caseText:'某工厂数智化贯通：生产、质量与设备数据实时上屏，异常自动推送责任人，问题从发现到闭环平均缩短一半，改善有数据可查。',metrics:['闭环周期','异常推送','数据可查']}
];

function findToolCase(text){
  var value=upper(text);
  for(var i=0;i<TOOL_CASES.length;i++){
    for(var j=0;j<TOOL_CASES[i].keys.length;j++){
      if(value.indexOf(upper(TOOL_CASES[i].keys[j]))>=0)return TOOL_CASES[i];
    }
  }
  return null;
}

function hasCaseNearby(card){
  if(card.querySelector('.case,.qily-application-case,[class*="case"]'))return true;
  var text=clean(card.textContent);
  return /案例|case/i.test(text);
}

function ensureStyles(){
  if(document.getElementById('qilyKnowledgeAssetV2Styles'))return;
  var style=document.createElement('style');
  style.id='qilyKnowledgeAssetV2Styles';
  style.textContent=[
    '.qily-application-case{margin-top:14px;padding:14px 15px;border:1px solid #cfe1dc;border-left:5px solid #0f6f73;border-radius:0 14px 14px 0;background:linear-gradient(135deg,#f7fbfa,#eef7f4);color:#315451;line-height:1.65}',
    '.qily-application-case strong{display:block;margin-bottom:5px;color:#0f4b5a!important;font-size:15px}',
    '.qily-application-case p{margin:0!important;color:#3a5756!important;font-size:14px;line-height:1.7}',
    '.qily-case-metrics{display:flex;flex-wrap:wrap;gap:6px;margin-top:9px}',
    '.qily-case-metrics span{padding:4px 8px;border:1px solid #c7ddd7;border-radius:999px;background:#fff;color:#41655f!important;font-size:12px;font-weight:800}',
    '.qily-knowledge-chain{box-sizing:border-box;width:100%;max-width:var(--qily-brief-content-axis,1180px);margin:30px auto 22px;padding:22px;border:1px solid #c9ded9;border-radius:20px;background:linear-gradient(180deg,#fff,#f3f9f7);box-shadow:0 8px 24px rgba(15,75,90,.06)}',
    '.qily-knowledge-chain h3{margin:0 0 7px;color:#0f4b5a!important;font-size:22px}',
    '.qily-knowledge-chain>p{margin:0 0 15px;color:#55706d!important;line-height:1.7}',
    '.qily-knowledge-chain-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}.qily-knowledge-chain-grid[data-count="2"],.qily-knowledge-chain-grid[data-count="4"]{grid-template-columns:repeat(2,minmax(0,1fr))}.qily-knowledge-chain-grid{}',
    '.qily-knowledge-chain a{display:block;padding:13px 14px;border:1px solid #d3e4df;border-radius:13px;background:#fff;color:#0f5965!important;text-decoration:none;font-weight:850;line-height:1.45}',
    '.qily-knowledge-chain a small{display:block;margin-top:4px;color:#617977!important;font-weight:650}',
    '.qily-knowledge-chain a:hover{border-color:#8dbdb5;box-shadow:0 7px 18px rgba(15,75,90,.09)}',
    '@media(max-width:760px){.qily-knowledge-chain-grid,.qily-knowledge-chain-grid[data-count="2"],.qily-knowledge-chain-grid[data-count="4"]{grid-template-columns:1fr}.qily-application-case{padding:13px}}'
  ].join('');
  document.head.appendChild(style);
}

function enrichToolCases(){
  var selectors=['.tool-card','.method-card','.brief-learning-card','.formula-card','.value-card'];
  var cards=Array.prototype.slice.call(article.querySelectorAll(selectors.join(',')));
  cards.forEach(function(card){
    if(hasCaseNearby(card))return;
    var heading=card.querySelector('h2,h3,h4,strong')||card;
    var found=findToolCase(clean(heading.textContent)+' '+clean(card.textContent).slice(0,180));
    if(!found)return;
    var box=document.createElement('div');
    box.className='qily-application-case';
    box.setAttribute('data-qily-case',found.code);
    box.innerHTML='<strong>应用案例｜教学推演</strong><p>'+found.caseText+'</p><div class="qily-case-metrics">'+found.metrics.map(function(metric){return '<span>'+metric+'</span>';}).join('')+'</div>';
    card.appendChild(box);
  });
}

function detectedTerms(){
  var text=upper(article.textContent);
  var found=[];
  TOOL_CASES.forEach(function(item){
    var hit=item.keys.some(function(key){return text.indexOf(upper(key))>=0;});
    if(hit&&!found.some(function(existing){return existing.code===item.code;}))found.push(item);
  });
  return found.slice(0,4);
}

function esc(value){return String(value||'').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');}

function relatedBriefings(){
  var raw=article.getAttribute('data-related-briefings');
  if(!raw)return [];
  try{
    var list=JSON.parse(raw);
    if(!Array.isArray(list))return [];
    return list.filter(function(item){return item&&item.u&&item.t;}).slice(0,2);
  }catch(e){return [];}
}

function ensureKnowledgeChain(){
  if(article.querySelector('.qily-knowledge-chain'))return;
  var terms=detectedTerms();
  var briefings=relatedBriefings();
  if(!terms.length&&!briefings.length)return;
  var panel=document.createElement('section');
  panel.className='qily-knowledge-chain';
  panel.setAttribute('aria-label','本期关联知识与项目能力');
  var links=terms.slice(0,2).map(function(item){
    return '<a href="/archive/knowledge/terminology/?opl='+encodeURIComponent(item.code)+'">OPL｜'+item.code+'<small>定义、口径、案例与培训确认</small></a>';
  });
  briefings.forEach(function(item){
    links.push('<a href="'+esc(item.u)+'">简报｜'+esc(item.t)+'<small>'+esc(item.s||'相关简报')+'</small></a>');
  });
  links.push('<a href="/notes/">代表项目<small>从方法进入项目证据与交付结果</small></a>');
  links.push('<a href="/archive/profile/tools/">改善工具<small>查看精益、IE与工程改善方法体系</small></a>');
  panel.innerHTML='<h3>关联知识链｜从理解到应用</h3><p>本期涉及的工具不孤立使用：先统一定义与数据口径，再结合现场案例选择方法，最后用项目证据验证并固化。</p><div class="qily-knowledge-chain-grid" data-count="'+links.length+'">'+links.join('')+'</div>';
  var checklists=Array.prototype.slice.call(article.querySelectorAll('.checklist')).filter(function(el){
    return !el.classList.contains('brief-terminology-audit');
  });
  var closing=article.querySelector('.closing-view,.closing');
  var anchor=checklists.length?checklists[checklists.length-1]:closing;
  if(anchor&&anchor.parentNode)anchor.parentNode.insertBefore(panel,anchor);
  else article.appendChild(panel);
}

ensureStyles();
enrichToolCases();
ensureKnowledgeChain();
})();
