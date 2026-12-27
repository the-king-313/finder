/* Finder app — الكتالوج + محرك البحث نفسه اللي في الموقع (منقول حرفيًا من index.html
   عشان النتايج تطلع زي الموقع بالظبط)، وبعده كود الواجهة. */
(function(){
'use strict';
var DB = { tools: [], categories: [] };
var REPO = 'https://github.com/the-king-313/finder';

function norm(s){return (s||'').toLowerCase().replace(/[\u064B-\u0652\u0640]/g,'').replace(/[أإآ]/g,'ا').replace(/ى/g,'ي').replace(/ة/g,'ه').replace(/ؤ/g,'و').replace(/ئ/g,'ي')}
function strip(w){return w.replace(/^(وال|بال|لل|ال|و)(?=.{3,})/,'')}
function toks(s){return norm(s).split(/[^a-z0-9\u0621-\u064A.#+<?$_-]+/).filter(Boolean)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function stem(w){
  if(!w||w.length<4)return w;
  if(/(ss|sh|ch|x|z)es$/.test(w))return w.slice(0,-2);
  if(/ies$/.test(w)&&w.length>4)return w.slice(0,-3)+'y';
  if(/s$/.test(w)&&!/ss$/.test(w))return w.slice(0,-1);
  if(/ions$/.test(w)&&w.length>5)return w.slice(0,-4);
  if(/ion$/.test(w)&&w.length>5)return w.slice(0,-3);
  if(/ing$/.test(w)&&w.length>6)return w.slice(0,-3);
  if(/ed$/.test(w)&&w.length>5)return w.slice(0,-2);
  if(/er$/.test(w)&&w.length>5)return w.slice(0,-2);
  return w;
}
var DF={},DF2={};
var CATEN={motion:'video audio motion montage podcast',web:'website web site cms',apps:'app apps game games mobile android',design:'design image images photo picture ui ux',dev:'code programming developer database dev',ai:'ai automation artificial intelligence',sec:'security password privacy protect',docs:'document documents pdf notes office ocr',mcp:'mcp server',skills:'skill skills agent'};
var ALIAS={'excalidraw/excalidraw':['design','ui','تصميم']};
function prep(){DF={};DF2={};DB.tools.forEach(function(t){t._k=t.kw.map(norm);t._ks=t._k.map(function(k){return stem(strip(k))});t._n=norm(t.name);t._d=toks(t.desc).map(strip).filter(function(w){return w.length>3});t._ds=t._d.map(stem);t._cat={};String(CATEN[t.cat]||'').split(' ').filter(Boolean).forEach(function(w){t._cat[stem(norm(w))]=1});var al=ALIAS[String(t.repo).toLowerCase()];if(al){al.forEach(function(w){t._k.push(norm(w));t._ks.push(stem(norm(w)))})}
  var seen={},seen2={};t._k.forEach(function(k,i){k=strip(k);if(!seen[k]){seen[k]=1;DF[k]=(DF[k]||0)+1}var st=t._ks[i];if(st&&!seen2[st]){seen2[st]=1;DF2[st]=(DF2[st]||0)+1}})})}
var STOPQ={};'عايز عايزه عاوز عاوزة اعمل اعمله ازاي اقدر محتاج احتاج محتاجه محتاجة اي ايه في من علي على عن بدل زي لي ده دي دا بتاع بتاعي ان اللي الي مع او كده بسهوله بسرعه ملفات ملف لو بتاعتي عندي انا ممكن يعني حاجه حاجات بدي بدها بحاجة ما غير تقل كمان قوي اوي شويه نفس حبتين tool tools اداه ادوات أداة أدوات برنامج programs software app apps'.split(' ').forEach(function(w){STOPQ[w]=1});
var VERB={},NOUN={};
[['اصغر صغر اضغط ضغط تصغير','compress ضغط تصغير'],['ادمج اجمع دمج','merge دمج'],['اقسم قسم فصل افصل تقسيم','split تقسيم'],['احول حول تحويل اغير','convert تحويل'],['اقرا اقراء قراءه افتح يفتح تفتح بفتح اشوف','reader viewer pdf قراءه'],['استخرج اطلع استخراج','extract استخراج'],['اكبر كبر تكبير','upscale تكبير'],['اشيل ازل احذف ازاله','remove ازاله'],['اصور تصوير','screenshot record تصوير'],['سجل اسجل تسجيل','record تسجيل'],['فرغ افرغ تفريغ','transcribe تفريغ'],['ترجم اترجم ترجمه','translate ترجمه'],['احمي احميه حمايه','protect security حمايه'],['شفر اشفر تشفير','encrypt تشفير'],['راقب اراقب مراقبه','monitor مراقبه'],['ابني ابنيه بناء','build بناء'],['اعدل عدل تعديل','edit تعديل'],['ارسم رسم','draw رسم'],['انسخ نسخ','backup نسخ'],['حلل تحليل','analytics تحليل'],['ولد اولد توليد','generate توليد'],['احجب حجب','block حظر'],['اكتب','write editor كتابه'],['ادير','manage ادارة'],['قص اقص تقص قطع تقطيع','cut trim']].forEach(function(p){p[0].split(' ').forEach(function(a){VERB[a]=(VERB[a]||'')+' '+p[1]})});
[['فوتوشوب','photo edit gimp صور تعديل'],['حاويات حاويه','docker container containers kubernetes'],['مونتاج','video editor editing مونتاج'],['طابعه طابعات','printer printing 3d slicer'],['تقارير تقرير','reports bi dashboard analytics'],['علاقات','crm customers'],['جماعي فريق','team chat collaboration'],['نزل انزل تنزيل تحميل حمل','download downloader تحميل'],['استبيان استبيانات','survey form forms'],['فورم نموذج','form forms survey'],['ايميل ايميلات بريد','email mail newsletter smtp'],['حجز مواعيد مواعيد','booking scheduling calendar appointments'],['بودكاست','podcast audio'],['كانبان مهام','kanban tasks project management todo'],['استضافه استضيف','hosting self-hosted deploy paas'],['العاب قديمه','emulator retro games'],['محاكي','emulator'],['مقالات','articles read-later bookmarks'],['بعدين','later read-later'],['محاسبه','accounting invoicing erp'],['اسعار','price tracker monitor'],['عرض تقديمي بوربوينت سلايدات بريزنتيشن برزنتيشن بريزينتيشن','presentation slides slideshow'],['بوستر اعلان','poster design graphic'],['استوديو','studio'],['موسيقي اغاني','music audio player'],['خرايط','maps'],['كاميرات كاميرا','camera cctv surveillance'],['تكرار مكرر','duplicate duplicates dedupe'],['تنضيف نضف نضيف تنظيف','clean cleaner cleanup'],['ويندوز','windows'],['لينكس','linux'],['ماك','macos mac'],['ادمن','admin dashboard'],['تعلم اتعلم','learning course tutorial'],['متجر','shop store ecommerce'],['دفع','payments billing'],['اشعارات','notifications alerts push'],['بث','streaming broadcast live'],['لايف','live streaming'],['شاشه','screen recorder'],['تيرمنال','terminal shell cli'],['اوامر','commands cli'],['جيت','git version control'],['api','api rest'],['مزامنه زامن','sync synchronization'],['خصوصيه','privacy'],['اعلانات','ads adblock'],['ترجمه','translation translate'],['ocr','ocr text extraction'],['اندرويد','android'],['ايفون','ios iphone'],['جوجل فوتو','photos gallery backup صور'],['اكسل','excel spreadsheet csv data بيانات'],['ورد','word docx'],['هاكرز هاكر اختراق','security attack protect حمايه امان'],['سيرفر سيرفري','server سيرفر'],['فواتير فاتوره','invoices فواتير محاسبه'],['عملاء','crm customers عملاء'],['مبيعات','sales crm مبيعات'],['خريطه خرايط','maps خرائط'],['لعبه العاب','game games العاب'],['مجسم','3d ثلاثي مجسمات'],['طباعه','printing طباعه'],['بطاقات','flashcards بطاقات'],['مذاكره ذاكر','study مذاكره'],['كتب','books ebook كتب'],['شهاده','certificate ssl https شهاده'],['لوحه','dashboard لوحه'],['ثغرات ثغره','vulnerability scanner ثغرات فحص'],['سحابه','cloud storage سحابه'],['ملاحظات','notes ملاحظات'],['مدير','manager ادارة مدير'],['شات بوت','chatbot شات بوت'],['فيديوهات','video فيديو'],['صور صوري','image photo صور'],['كلمات سر','password كلمات سر'],['باسورد باسوورد','password'],['سي في سيره','resume cv'],['تصميم تصميمات','design ui ux'],['تحويل صيغه','convert converter'],['ضغط','compress zip'],['محرر','editor ide'],['يكتب يكتبلي اكتب اكتبلي كتب كتابه','write editor code'],['مكتوب لمكتوب نص','transcribe transcription speech subtitle']].forEach(function(p){p[0].split(' ').forEach(function(a){NOUN[a]=(NOUN[a]||'')+' '+p[1]})});
var GENN={};[['فيديو','video'],['صوت','audio'],['صور','image photo'],['صوره','image photo'],['تصميم','design'],['برمجه','programming developer code'],['مبرمج مبرمجين','developer programming'],['ذكاء اصطناعي','ai'],['امان','security'],['مستندات مستند','document'],['موقع مواقع','website web'],['تطبيق تطبيقات','app'],['قاعده قواعد','database sql'],['بيانات','data database'],['شبكه','network'],['موبايل','mobile android ios'],['اندرويد','android'],['ايفون','ios iphone'],['بوت','bot'],['كود اكواد','code'],['ملاحظه','notes'],['شرح','docs']].forEach(function(p){p[0].split(' ').forEach(function(a){GENN[a]=(GENN[a]||'')+' '+p[1]})});
var WEAK={};'حجم بيانات تطبيق موقع ويب برنامج اداه ادوات سريع مجاني مجانيه tool tools app apps software program programs free best online site website service services utility utilities thing things stuff'.split(' ').forEach(function(w){WEAK[w]=1});
function qtokens(raw,norm,strip,toks){
  var base=toks(raw).filter(function(w){return !STOPQ[w]}),out={},list=[];
  function add(w,wt){w=strip(w);if(!w||STOPQ[w])return;if(out[w]===undefined){out[w]=list.length;list.push([w,wt])}else if(list[out[w]][1]<wt)list[out[w]][1]=wt}
  function look(w,map,wt){var v=map[w];if(v)v.split(' ').filter(Boolean).forEach(function(x){add(norm(x),wt)})}
  base.forEach(function(w){
    add(w,WEAK[strip(w)]?0.35:1);
    var forms=[];
    if(w.length>=5){if(/[يه]$/.test(w))forms.push(w.slice(0,-1));if(/^[لبكف]/.test(w))forms.push(w.slice(1))}
    if(w.length>=6&&/^[لبكف]/.test(w)&&/[يه]$/.test(w))forms.push(w.slice(1,-1));
    if(w.length>=5&&/^[بيتنه]/.test(w))forms.push(w.slice(1));
    if(w.length>=6&&/^بت/.test(w))forms.push(w.slice(2));
    if(w.length>=6&&/^بي/.test(w))forms.push(w.slice(2));
    forms.forEach(function(f){if(DF[f]!==undefined)add(f,0.85)});
    [w].concat(forms).forEach(function(f){look(f,VERB,0.6);look(f,NOUN,1);look(f,GENN,0.45)});
  });
  return list;
}
function wt(tok){var n=DB.tools.length,st=stem(strip(tok)),df=DF2[st]||DF[strip(tok)]||1,dfx=Math.max(1,Math.min(df,n-1)),w=0.5+1.5*Math.log(n/dfx)/Math.log(n);return /^[<$]|[:()]/.test(tok)?w*2:w}
function fmt(n){if(!n)return '';return '⭐ '+(n>=10000?Math.round(n/1000)+'k':n>=1000?(Math.round(n/100)/10)+'k':n)}
var SORT='rel';
function score(raw){
  var q=norm(raw),L=qtokens(raw,norm,strip,toks),out=[];
  var qw=q.split(/[^a-z0-9\u0621-\u064A.#+]+/).filter(Boolean);
  DB.tools.forEach(function(t){
    var s=0,why=[];
    if(t._n.length>2){
      if(qw.indexOf(t._n)>-1){s+=4*wt(t._n);why.push(t.name)}
      else if(t._n.length>6&&q.indexOf(t._n)>-1){s+=0.8;why.push(t.name)}
    }
    var tb=L.map(function(){return 0}),tw=L.map(function(){return -1});
    t._k.forEach(function(k,i){
      var kk=strip(k),ks=t._ks[i];
      L.forEach(function(p,j){
        var x=p[0],m=p[1],w=wt(x),sc=0;
        if(x===kk||x===k||ks===stem(x))sc=3;
        else if(kk.indexOf(' ')>0&&q.indexOf(kk)>-1)sc=2.6*kk.split(' ').length;
        else if(kk.length>=4&&x.length>=4&&(x.indexOf(kk)===0||kk.indexOf(x)===0))sc=1.6;
        sc*=m*w;if(sc>tb[j]){tb[j]=sc;tw[j]=i}});
    });
    var used={};
    tb.forEach(function(v,j){if(v>0&&tw[j]>=0&&!used[tw[j]]){used[tw[j]]=1;s+=v;var kw=t.kw[tw[j]];if(why.indexOf(kw)<0)why.push(kw)}});
    L.forEach(function(p){var x=p[0];if(x.length>3&&(t._d.indexOf(x)>-1||t._ds.indexOf(stem(x))>-1))s+=.25*p[1]});
    L.forEach(function(p){if(p[1]>=0.9&&p[0].length>3&&t._cat[stem(p[0])])s+=0.8});
    if(s>0){if(t.stars)s+=Math.min(1.2,0.5*Math.log10(Math.max(1,t.stars/1000)));if(!t.auto)s+=0.6;out.push({t:t,s:s,why:why})}
  });
  out.sort(function(a,b){return b.s-a.s});
  return out;
}

var DATA_URL = '../tools.json';
var SITE = '../';
var loaded = false, failed = false, lastQuery = '';

function $(id){ return document.getElementById(id); }
function num(n){ if(!n) return ''; return n >= 10000 ? Math.round(n/1000)+'k' : n >= 1000 ? (Math.round(n/100)/10)+'k' : String(n); }
function commas(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }

var MONTHS = ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'];
function arDate(iso){
  var p = String(iso || '').slice(0,10).split('-');
  if(p.length !== 3) return '';
  var d = +p[2], m = +p[1] - 1;
  if(!d || isNaN(m) || !MONTHS[m]) return '';
  return d + ' ' + MONTHS[m];
}
function licInfo(lic){
  var v = String(lic || '').trim();
  if(!v) return { t: 'مش مذكور', note: 'الكتالوج مافيهوش رخصة للأداة دي' };
  if(v === 'NOASSERTION') return { t: 'مش معروف', note: 'GitHub ماعرفش يحدد الرخصة' };
  if(v === 'NO-LICENSE-FILE') return { t: 'مفيش ملف رخصة', note: 'المستودع مافيهوش ملف LICENSE' };
  return { t: v, note: '' };
}
function catLabel(id){
  for(var i = 0; i < DB.categories.length; i++) if(DB.categories[i].id === id) return DB.categories[i].label;
  return id;
}
function inCat(id){ return DB.tools.filter(function(t){ return t.cat === id; }); }
function byStars(a, b){ return (b.stars || 0) - (a.stars || 0); }
function newest(){
  var best = '';
  DB.tools.forEach(function(t){ if(t.stars_at && t.stars_at > best) best = t.stars_at; });
  return best;
}
function toolHref(repo){ return '#/t/' + String(repo).split('/').map(encodeURIComponent).join('/'); }

var I_BACK = '<svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9 5l7 7-7 7"/></svg>';
var I_CHEV = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M14 6l-6 6 6 6"/></svg>';
var I_SHARE = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V4"/><path d="M8.5 7.5L12 4l3.5 3.5"/><path d="M5.5 13v5.5a1.5 1.5 0 001.5 1.5h10a1.5 1.5 0 001.5-1.5V13"/></svg>';
var I_EMPTY = '<svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/><path d="M8.4 8.4l5.2 5.2"/></svg>';

function setView(html){
  var v = $('view');
  v.innerHTML = html;
  v.scrollTop = 0;
  paintVotes(v);
}

function markNav(tab){
  [].forEach.call(document.querySelectorAll('.nav .tab'), function(a){
    a.classList.toggle('on', a.getAttribute('data-tab') === tab);
  });
}

/* ---------- البحث ---------- */
var EXAMPLES = ['أحوّل فيديو لـ mp4 وأصغّر حجمه', 'أعمل تطبيق أندرويد', 'أفحص موقعي من الثغرات', 'أفرّغ صوت لنص', 'أعمل لوجو'];

function renderHome(){
  markNav('search');
  var chips = EXAMPLES.slice(0, 4).map(function(e){ return '<button type="button" class="chip" data-ex="' + esc(e) + '">' + esc(e) + '</button>'; }).join('');
  setView(
    '<div class="screen home">' +
      '<div class="brandrow">' +
        '<div class="brand"><div class="mark">' + '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>' + '</div><div class="brandname">Finder</div></div>' +
        '<div class="tag">مفتوح المصدر · مجاني</div>' +
      '</div>' +
      '<div class="hero">' +
        '<h1>قولّي محتاج <em>إيه</em><br>وأقولك أنسب أداة</h1>' +
        '<div class="lede">اكتب اللي عايز تعمله بالعربي أو الإنجليزي، أو الصق جزء من الكود.</div>' +
        '<form class="searchcard" id="sform">' +
          '<textarea class="qbox" id="q" rows="2" enterkeyhint="search" placeholder="مثال: أحوّل فيديو لـ mp4 وأصغّر حجمه">' + esc(lastQuery) + '</textarea>' +
          '<button class="btn-primary" type="submit">دوّر على أنسب أداة</button>' +
        '</form>' +
        '<div class="chips">' + chips + '</div>' +
      '</div>' +
      '<div class="count"><b>' + commas(DB.tools.length) + '</b> أداة مفتوحة المصدر · بتزيد كل يوم</div>' +
    '</div>'
  );
  var q = $('q');
  $('sform').addEventListener('submit', function(e){ e.preventDefault(); go(q.value); });
  q.addEventListener('keydown', function(e){
    if(e.key === 'Enter' && !e.shiftKey){ e.preventDefault(); go(q.value); }
  });
  [].forEach.call(document.querySelectorAll('.chip[data-ex]'), function(b){
    b.addEventListener('click', function(){ q.value = b.getAttribute('data-ex'); go(q.value); });
  });
  if(!lastQuery) { /* فاضي */ }
}

function go(text){
  var t = String(text || '').trim();
  if(!t) { $('q') && $('q').focus(); return; }
  lastQuery = t;
  location.hash = '#/q/' + encodeURIComponent(t);
}

/* ---------- النتايج ---------- */
var PAGE = 6, shown = PAGE;

function renderResults(raw){
  markNav('');
  lastQuery = raw;
  shown = PAGE;
  var all = score(raw);
  if(!all.length) return renderEmpty(raw);

  var top = all[0].s;
  var list = SORT === 'stars'
    ? all.filter(function(r){ return r.s >= top * 0.45; }).sort(function(a, b){ return (b.t.stars || 0) - (a.t.stars || 0); })
    : all;

  var head =
    '<div class="navrow"><a class="iconbtn" href="#/" aria-label="رجوع">' + I_BACK + '</a>' +
    '<div class="querypill">' + esc(raw) + '</div></div>' +
    '<div class="seg">' +
      '<button type="button" data-s="rel"' + (SORT === 'rel' ? ' class="on"' : '') + '>الأنسب</button>' +
      '<button type="button" data-s="stars"' + (SORT === 'stars' ? ' class="on"' : '') + '>الأعلى نجوم</button>' +
    '</div>';

  var body = list.slice(0, shown).map(function(r, i){ return card(r, i === 0); }).join('');
  var more = list.length > shown
    ? '<button type="button" class="more" id="more">عرض المزيد (' + (list.length - shown) + ')</button>'
    : '<div class="hintline">' + list.length + ' نتيجة من الكتالوج</div>';

  setView('<div class="screen">' + head + body + more + '</div>');

  [].forEach.call(document.querySelectorAll('.seg button'), function(b){
    b.addEventListener('click', function(){ SORT = b.getAttribute('data-s'); renderResults(raw); });
  });
  var m = $('more');
  if(m) m.addEventListener('click', function(){ shown += PAGE; renderResults(raw); });
  bindCards();
}

function card(r, best){
  var t = r.t;
  return '<div class="result' + (best ? ' best' : '') + '" data-href="' + toolHref(t.repo) + '">' +
    (best ? '<span class="badge">' + (SORT === 'stars' ? 'الأعلى نجوم' : 'الأنسب') + '</span>' : '') +
    '<div class="rhead"><a class="rname" href="' + toolHref(t.repo) + '">' + esc(t.name) + '</a>' +
      (t.stars ? '<span class="stars"><b>★</b> ' + num(t.stars) + '</span>' : '') + '</div>' +
    '<div class="rdesc">' + esc(t.desc) + '</div>' +
    (r.why.length ? '<div class="why">اتطابق على: <b dir="auto">' + esc(r.why.slice(0, 5).join(' · ')) + '</b></div>' : '') +
    '<div class="ractions">' +
      '<a class="linkgh" href="https://github.com/' + esc(t.repo) + '" target="_blank" rel="noopener nofollow">GitHub ↗</a>' +
      voteBtn(t.repo, 'vote') +
    '</div></div>';
}

function bindCards(){
  [].forEach.call(document.querySelectorAll('.result[data-href]'), function(el){
    el.addEventListener('click', function(e){
      if(e.target.closest('a,button')) return;
      location.hash = el.getAttribute('data-href');
    });
  });
}

function voteBtn(repo, cls){
  return '<button type="button" class="' + cls + '" data-vote data-t="' + esc(String(repo).toLowerCase()) + '">👍 مفيدة <span class="n"></span></button>';
}

/* ---------- مفيش نتايج ---------- */
function renderEmpty(raw){
  markNav('');
  setView(
    '<div class="screen">' +
      '<div class="navrow"><a class="iconbtn" href="#/" aria-label="رجوع">' + I_BACK + '</a><div class="querypill">' + esc(raw) + '</div></div>' +
      '<div class="empty">' +
        '<div class="ring">' + I_EMPTY + '</div>' +
        '<h2>ملقيتش أداة بالكلمات دي</h2>' +
        '<p>جرّب توصفها بكلمات تانية، أو بص في الأقسام يمكن تلاقي حاجة قريبة.</p>' +
        '<a class="btn-ghost" href="#/sections">شوف الأقسام</a>' +
        '<div class="hint">لو الأداة مش موجودة أصلاً، تقدر <a href="' + REPO + '/issues" target="_blank" rel="noopener"><u>تضيفها على GitHub</u></a></div>' +
      '</div>' +
    '</div>'
  );
}

/* ---------- تفاصيل الأداة ---------- */
function renderDetail(repo){
  markNav('');
  var t = null, low = String(repo).toLowerCase();
  for(var i = 0; i < DB.tools.length; i++){ if(String(DB.tools[i].repo).toLowerCase() === low){ t = DB.tools[i]; break; } }
  if(!t){
    setView('<div class="screen"><div class="navrow"><a class="iconbtn" href="#/" aria-label="رجوع">' + I_BACK + '</a><div class="querypill">' + esc(repo) + '</div></div>' +
      '<div class="empty"><h2>الأداة دي مش في الكتالوج</h2><p>يمكن الكتالوج لسه بيتحدث. جرّب تدوّر عليها بالاسم.</p>' +
      '<a class="btn-ghost" href="#/">دوّر من الأول</a></div></div>');
    return;
  }
  var li = licInfo(t.lic);
  var rel = inCat(t.cat).filter(function(x){ return x.repo !== t.repo; }).sort(byStars).slice(0, 4);
  var kw = (t.kw || []).slice(0, 10).map(function(k){ return '<span class="chip">' + esc(k) + '</span>'; }).join('');

  setView(
    '<div class="screen">' +
      '<div class="navrow"><a class="iconbtn" href="#/" aria-label="رجوع">' + I_BACK + '</a><div class="spacer"></div>' +
        '<button type="button" class="iconbtn" id="share" aria-label="شارك">' + I_SHARE + '</button></div>' +
      '<div class="dhead">' +
        '<div class="dname">' + esc(t.name) + '</div>' +
        '<div class="drepo">' + esc(t.repo) + '</div>' +
        '<div class="dstats">' + (t.stars ? '<span class="num">★ ' + num(t.stars) + '</span><span class="sep"></span>' : '') +
          '<span>' + (t.stars_at ? 'النجوم متقراه في ' + arDate(t.stars_at) : 'النجوم مش متسجلة') + '</span></div>' +
      '</div>' +
      '<div class="ddesc">' + esc(t.desc) + '</div>' +
      '<div class="factgrid">' +
        '<div class="fcell"><span class="fl">القسم</span><span class="fv">' + esc(catLabel(t.cat)) + '</span></div>' +
        '<div class="fcell"><span class="fl">الرخصة</span><span class="fv">' + esc(li.t) + '</span>' + (li.note ? '<span class="fvnote">' + esc(li.note) + '</span>' : '') + '</div>' +
        '<div class="fcell"><span class="fl">النجوم</span><span class="fv">' + (t.stars ? '★ ' + num(t.stars) : 'مش متسجلة') + '</span></div>' +
        '<div class="fcell"><span class="fl">عدد الأدوات في القسم</span><span class="fv">' + commas(inCat(t.cat).length) + '</span></div>' +
      '</div>' +
      (kw ? '<div class="kwlabel">كلمات مفتاحية</div><div class="chips">' + kw + '</div>' : '') +
      (rel.length ? '<div class="relhead">أدوات تانية في نفس القسم</div><div class="rellist">' +
        rel.map(function(x){ return '<a class="relrow" href="' + toolHref(x.repo) + '"><span class="rn">' + esc(x.name) + '</span><span class="rs">' + (x.stars ? '<b>★</b> ' + num(x.stars) : '') + '</span></a>'; }).join('') +
        '</div>' : '') +
      '<div class="hintline" id="vhint"></div>' +
      '<div class="footactions">' +
        '<a class="btn-primary" href="https://github.com/' + esc(t.repo) + '" target="_blank" rel="noopener nofollow">افتح على GitHub</a>' +
        voteBtn(t.repo, 'btn-ghost') +
      '</div>' +
    '</div>'
  );

  var s = $('share');
  if(s) s.addEventListener('click', function(){ share(t); });
}

function share(t){
  var url = location.origin + location.pathname + toolHref(t.repo);
  var text = t.name + ' — أداة مفتوحة المصدر من Finder';
  if(navigator.share){ navigator.share({ title: t.name, text: text, url: url }).catch(function(){}); return; }
  if(navigator.clipboard && navigator.clipboard.writeText){
    navigator.clipboard.writeText(url).then(function(){
      var h = $('vhint'); if(h) h.textContent = 'اتنسخ لينك الأداة ✓';
    }).catch(function(){});
    return;
  }
  var h = $('vhint'); if(h) h.textContent = url;
}

/* ---------- الأقسام ---------- */
function renderSections(){
  markNav('sections');
  var main = DB.categories.filter(function(c){ return c.id !== 'skills' && c.id !== 'mcp'; });
  var mainTotal = main.reduce(function(s, c){ return s + inCat(c.id).length; }, 0);
  var skills = inCat('skills').length, mcps = inCat('mcp').length;

  function rows(list){
    return list.map(function(c){
      var n = inCat(c.id).length;
      return '<a class="catrow" href="#/cat/' + esc(c.id) + '"><span class="cname">' + esc(c.label) + '</span>' +
        '<span class="cright"><span class="cnum">' + commas(n) + '</span>' + I_CHEV + '</span></a>';
    }).join('');
  }

  setView(
    '<div class="screen">' +
      '<div class="screen-title">الأقسام</div>' +
      '<div class="sechead"><span>الأدوات</span><span class="sn">' + commas(mainTotal) + '</span></div>' +
      '<div class="catlist">' + rows(main.sort(function(a, b){ return inCat(b.id).length - inCat(a.id).length; })) + '</div>' +
      '<div class="sechead"><span>المهارات</span><span class="sn">' + commas(skills) + '</span></div>' +
      '<div class="catlist"><a class="catrow" href="#/cat/skills"><span class="cname">كل المهارات</span><span class="cright"><span class="cnum">' + commas(skills) + '</span>' + I_CHEV + '</span></a></div>' +
      '<div class="sechead"><span>سيرفرات MCP</span><span class="sn">' + commas(mcps) + '</span></div>' +
      '<div class="catlist"><a class="catrow" href="#/cat/mcp"><span class="cname">كل السيرفرات</span><span class="cright"><span class="cnum">' + commas(mcps) + '</span>' + I_CHEV + '</span></a></div>' +
    '</div>'
  );
}

/* ---------- قسم واحد ---------- */
var catShown = 20;
function renderCat(id){
  markNav('sections');
  catShown = 20;
  var list = inCat(id).sort(byStars);
  if(!list.length){ location.hash = '#/sections'; return; }
  drawCat(id, list);
}
function drawCat(id, list){
  setView(catBody(id, list));
  var m = $('more');
  if(m) m.addEventListener('click', function(){ catShown += 20; drawCat(id, list); });
}
function catBody(id, list){
  var part = list.slice(0, catShown);
  return '<div class="screen">' +
    '<div class="navrow"><a class="iconbtn" href="#/sections" aria-label="رجوع">' + I_BACK + '</a>' +
      '<div class="querypill">' + esc(catLabel(id)) + ' · ' + commas(list.length) + '</div></div>' +
    '<div class="rellist">' + part.map(function(t){
      return '<a class="relrow tool" href="' + toolHref(t.repo) + '">' +
        '<span class="rtop"><span class="rn">' + esc(t.name) + '</span><span class="rs">' + (t.stars ? '<b>★</b> ' + num(t.stars) : '') + '</span></span>' +
        '<span class="rdesc">' + esc(t.desc) + '</span></a>';
    }).join('') + '</div>' +
    (list.length > catShown ? '<button type="button" class="more" id="more">عرض المزيد (' + (list.length - catShown) + ')</button>' : '') +
  '</div>';
}

/* ---------- عن التطبيق ---------- */
function renderAbout(){
  markNav('about');
  var main = DB.categories.filter(function(c){ return c.id !== 'skills' && c.id !== 'mcp'; });
  var mainTotal = main.reduce(function(s, c){ return s + inCat(c.id).length; }, 0);
  var last = newest();
  setView(
    '<div class="screen about">' +
      '<div class="screen-title">عن التطبيق</div>' +
      '<p>Finder بيجمع أدوات مفتوحة المصدر ومجانية في مكان واحد. تكتب اللي محتاجه بالعربي أو الإنجليزي، وهو يقولك أنسب أداة للشغلانة دي.</p>' +
      '<p>البحث كله بيحصل في متصفحك: مفيش سيرفر بيرشح ومفيش حاجة بتتبعت لحد.</p>' +
      '<div class="factgrid">' +
        '<div class="fcell"><span class="fl">عدد الأدوات</span><span class="fv">' + commas(mainTotal) + '</span></div>' +
        '<div class="fcell"><span class="fl">عدد الأقسام</span><span class="fv">' + commas(main.length) + '</span></div>' +
        '<div class="fcell"><span class="fl">مهارات + سيرفرات MCP</span><span class="fv">' + commas(inCat('skills').length) + ' + ' + commas(inCat('mcp').length) + '</span></div>' +
        '<div class="fcell"><span class="fl">آخر تحديث للنجوم</span><span class="fv">' + esc(arDate(last) || 'مش معروف') + '</span></div>' +
      '</div>' +
      '<div class="quote">مفيش تسجيل ولا إعلانات ولا تتبع. زرار «مفيدة» بيتحفظ برقم عشوائي من متصفحك على Supabase، من غير اسم أو إيميل، والرقم تقريبي مش عدد ناس متحقق منها.</div>' +
      '<div class="catlist">' +
        '<a class="catrow" href="' + SITE + '"><span class="cname">الموقع الكامل</span><span class="cright">' + I_CHEV + '</span></a>' +
        '<a class="catrow" href="' + REPO + '" target="_blank" rel="noopener"><span class="cname">الكود على GitHub</span><span class="cright">' + I_CHEV + '</span></a>' +
        '<a class="catrow" href="' + REPO + '/issues" target="_blank" rel="noopener"><span class="cname">اقترح أداة</span><span class="cright">' + I_CHEV + '</span></a>' +
      '</div>' +
      '<div class="hintline">الكتالوج بيتحدث كل يوم أوتوماتيك من GitHub.</div>' +
    '</div>'
  );
}

/* ---------- التقييمات (نفس نظام الموقع) ---------- */
var V_URL = 'https://oiaybgkliooxmyssfjve.supabase.co', V_KEY = 'sb_publishable_IIQzguWhUa3QLYderHgEcw_Y0uNTGV3';
var counts = {}, vready = false, voted = {};
function ls(k, v){
  try { if(v === undefined) return localStorage.getItem(k); localStorage.setItem(k, v); } catch(e){ return null; }
}
var voter = ls('finder_voter');
if(!voter || !/^[0-9a-f-]{36}$/.test(voter)){
  voter = (window.crypto && crypto.randomUUID) ? crypto.randomUUID() : null;
  if(voter) ls('finder_voter', voter);
}
try { (JSON.parse(ls('finder_voted') || '[]')).forEach(function(t){ voted[t] = 1; }); } catch(e){}

function vcall(fn, body){
  return fetch(V_URL + '/rest/v1/rpc/' + fn, {
    method: 'POST',
    headers: { 'apikey': V_KEY, 'Content-Type': 'application/json' },
    body: JSON.stringify(body || {})
  }).then(function(r){ if(!r.ok) throw 0; return r.text(); }).then(function(t){ return t ? JSON.parse(t) : null; });
}

function paintVotes(root){
  [].forEach.call((root || document).querySelectorAll('[data-vote]'), function(b){
    var t = String(b.getAttribute('data-t')).toLowerCase(), n = counts[t] || 0, s = b.querySelector('.n');
    b.classList.toggle('on', !!voted[t]);
    b.disabled = !vready || !voter;
    if(s) s.textContent = vready ? (n > 0 ? '· ' + n : '') : '';
    b.firstChild.nodeValue = voted[t] ? '👍 فادتني ' : '👍 مفيدة ';
  });
}

function loadCounts(){
  return vcall('get_counts').then(function(rows){
    counts = {};
    (rows || []).forEach(function(r){ counts[r.target] = Number(r.n); });
    vready = true; paintVotes();
  }).catch(function(){ vready = false; paintVotes(); });
}

document.addEventListener('click', function(e){
  var b = e.target.closest && e.target.closest('[data-vote]');
  if(!b || b.disabled || !voter) return;
  var t = String(b.getAttribute('data-t')).toLowerCase(), on = !voted[t];
  b.disabled = true;
  vcall(on ? 'cast_vote' : 'remove_vote', { p_target: t, p_voter: voter }).then(function(){
    if(on) voted[t] = 1; else delete voted[t];
    ls('finder_voted', JSON.stringify(Object.keys(voted)));
    return loadCounts();
  }).catch(function(){
    b.disabled = false;
    var h = $('vhint');
    if(h) h.textContent = 'مقدرناش نسجل التقييم دلوقتي. جرّب كمان شوية.';
  });
});

/* ---------- الراوتر ---------- */
function route(){
  var h = location.hash || '#/';
  var m;
  if(!loaded){
    markNav('');
    if(failed){
      setView('<div class="screen"><div class="empty"><h2>مش قادر أجيب الكتالوج</h2>' +
        '<p>يمكن النت واقف. جرّب تاني، أو افتح الموقع.</p>' +
        '<button type="button" class="btn-ghost" id="retry">جرّب تاني</button>' +
        '<div class="hint"><a href="' + SITE + '"><u>افتح الموقع</u></a></div></div></div>');
      var r = $('retry');
      if(r) r.addEventListener('click', function(){ failed = false; route(); load(); });
    } else {
      setView('<div class="screen"><div class="loader"><div><div class="spin"></div><div>بجيب الكتالوج…</div></div></div></div>');
    }
    return;
  }
  if(h === '#/' || h === '#' || h === '') return renderHome();
  if(h === '#/sections') return renderSections();
  if(h === '#/about') return renderAbout();
  if((m = h.match(/^#\/q\/(.+)$/))) return renderResults(decodeURIComponent(m[1]));
  if((m = h.match(/^#\/cat\/([a-z0-9-]+)$/))) return renderCat(m[1]);
  if((m = h.match(/^#\/t\/(.+)$/))) return renderDetail(decodeURIComponent(m[1]));
  return renderHome();
}

function load(){
  return fetch(DATA_URL, { cache: 'no-cache' }).then(function(r){
    if(!r.ok) throw 0;
    return r.json();
  }).then(function(d){
    if(!d || !d.tools || !d.tools.length) throw 0;
    DB = d; prep(); loaded = true; failed = false;
    route();
    loadCounts();
  }).catch(function(){
    failed = true; route();
  });
}

window.addEventListener('hashchange', route);
if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function(){ route(); load(); });
else { route(); load(); }

if('serviceWorker' in navigator){
  window.addEventListener('load', function(){ navigator.serviceWorker.register('sw.js').catch(function(){}); });
}
})();
