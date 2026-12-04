/* azgraphs.js — گراف‌های راست‌به‌چپ و داده‌محور برای «از نو». بدون وابستگی. همه‌ی API‌ها: AZG.<نوع>(container, options) → {redraw}
   قاعده‌ها: ۱) SVG راست‌به‌چپ و با عرض واقعی فریم (مقیاس ۱:۱)، هیچ‌چیز بیرون نمی‌زند.
   ۲) متن ≥ ۱۳px و فاصله‌ی حروف ۰. ۳) هیچ عددی ساخته نمی‌شود: گانت مدت را از ورودی می‌گیرد و منبع یا «تخمین» را می‌خواهد.
   ۴) رنگ گروه با کلاس azg-g1..g4 روی خود عنصر (وراثت متغیر CSS در SVG). */
(function(global){
'use strict';
var FS=13,FONT='Vazirmatn,Tahoma,"Segoe UI",sans-serif';
var DIG='۰۱۲۳۴۵۶۷۸۹';
function dn(n){return n===.5?'نیم':fa(n)}
function fa(n){return String(n).replace('.','٫').replace(/\d/g,function(d){return DIG[d]})}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
var mc=document.createElement('canvas').getContext('2d');
function tw(s,px,w){mc.font=(w||400)+' '+px+'px '+FONT;return mc.measureText(String(s)).width}
function wrapPx(s,px,maxW,maxLines,w){
  var words=String(s).split(/\s+/).filter(Boolean),lines=[],cur='';
  words.forEach(function(x){var t=cur?cur+' '+x:x;if(cur&&tw(t,px,w)>maxW){lines.push(cur);cur=x}else cur=t});
  if(cur)lines.push(cur);
  if(maxLines&&lines.length>maxLines){var keep=lines.slice(0,maxLines-1),rest=lines.slice(maxLines-1).join(' ');
    while(tw(rest+'…',px,w)>maxW&&rest.length>3)rest=rest.slice(0,-1);keep.push(rest+'…');lines=keep}
  return lines;
}
function tsp(lines,x,y0,lh){return lines.map(function(l,k){return '<tspan x="'+x.toFixed(1)+'" y="'+(y0+k*lh).toFixed(1)+'">'+esc(l)+'</tspan>'}).join('')}
function gcls(g){return 'azg-g'+(((g|0)-1+4)%4+1)}           /* گروه ۱..۴ → کلاس رنگ */
function width(wrap,min){return Math.max(min||200,Math.floor(wrap.clientWidth||(wrap.parentNode&&wrap.parentNode.clientWidth)||640))}
function tipFor(wrap){var t=wrap.querySelector('.azg-tip');if(!t){t=document.createElement('div');t.className='azg-tip';wrap.appendChild(t)}return t}
function place(tip,wrap,el){
  var r=wrap.getBoundingClientRect(),e=el.getBoundingClientRect();
  var l=e.left-r.left+wrap.scrollLeft+e.width/2-tip.offsetWidth/2;l=Math.max(4,Math.min(l,wrap.scrollWidth-tip.offsetWidth-4));
  var t=e.top-r.top-tip.offsetHeight-6;if(t<2)t=e.bottom-r.top+6;t=Math.min(t,wrap.clientHeight-tip.offsetHeight-2);
  tip.style.left=l+'px';tip.style.top=Math.max(2,t)+'px';
}
function hover(wrap,svg,sel,textOf){
  var tip=tipFor(wrap);
  svg.querySelectorAll(sel).forEach(function(el){
    el.addEventListener('mouseenter',function(){tip.textContent=textOf(el);tip.classList.add('on');place(tip,wrap,el)});
    el.addEventListener('focus',function(){tip.textContent=textOf(el);tip.classList.add('on');place(tip,wrap,el)});
    el.addEventListener('mouseleave',function(){tip.classList.remove('on')});
    el.addEventListener('blur',function(){tip.classList.remove('on')});
  });
}
/* ساخت فریم + svg، و بازکشیدن فقط وقتی عرض واقعاً عوض شد */
function mount(box,draw,label){
  box.classList.add('azg');
  var wrap=box.querySelector('.azg-wrap');
  if(!wrap){wrap=document.createElement('div');wrap.className='azg-wrap';box.appendChild(wrap)}
  var svg=wrap.querySelector('svg');
  if(!svg){svg=document.createElementNS('http://www.w3.org/2000/svg','svg');svg.setAttribute('role','img');svg.setAttribute('direction','rtl');wrap.insertBefore(svg,wrap.firstChild)}
  var last=0,timer=0;
  function go(){last=Math.round(wrap.clientWidth);draw(wrap,svg)}
  go();
  if(window.ResizeObserver){new ResizeObserver(function(){var w=Math.round(wrap.clientWidth);if(!w||Math.abs(w-last)<2)return;clearTimeout(timer);timer=setTimeout(go,60)}).observe(wrap)}
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(go);
  return {redraw:go,svg:svg,wrap:wrap};
}
function need(o,k,what){if(o[k]==null)throw new Error('AZG: '+what+' لازم است ('+k+')')}
function uid(){return 'azg'+Math.random().toString(36).slice(2,8)}

/* ═════ رادار ═════ options: {axes:[برچسب], series:[{name,values:[۰..max],role:'main'|'ref'}], max:5, group:1..4, title} */
function radar(box,o){
  need(o,'axes','محورها');need(o,'series','سری‌ها');var max=o.max||5,n=o.axes.length;
  return mount(box,function(wrap,svg){
    var W=width(wrap),H=Math.round(Math.min(380,Math.max(300,W*.8)));
    var labW=Math.max.apply(null,o.axes.map(function(a){return Math.min(150,tw(a,FS,600))}));
    var cx=W/2,cy=H/2,R=Math.max(40,Math.min(cx-labW-24,cy-38)),h='';
    function pt(i,v){var a=-Math.PI/2+i*2*Math.PI/n;return [cx+R*v/max*Math.cos(a),cy+R*v/max*Math.sin(a)]}
    for(var r=1;r<=max;r++){h+='<polygon points="'+o.axes.map(function(_,i){return pt(i,r).map(function(x){return x.toFixed(1)}).join(',')}).join(' ')+'" fill="none" stroke="var(--azg-bd)" stroke-width="1"/>'}
    o.axes.forEach(function(a,i){
      var p=pt(i,max),q=pt(i,max*1.0),c=Math.cos(-Math.PI/2+i*2*Math.PI/n),s=Math.sin(-Math.PI/2+i*2*Math.PI/n);
      h+='<line x1="'+cx+'" y1="'+cy+'" x2="'+p[0].toFixed(1)+'" y2="'+p[1].toFixed(1)+'" stroke="var(--azg-bd)"/>';
      var lx=cx+(R+12)*c,ly=cy+(R+12)*s+(s>.3?FS:s<-.3?0:FS/2-2);
      /* در صفحه‌ی راست‌به‌چپ start لبه‌ی راست است: سمت چپ مرکز → end، سمت راست → start */
      var an=Math.abs(c)<.25?'middle':(c<0?'end':'start');
      h+='<text x="'+lx.toFixed(1)+'" y="'+ly.toFixed(1)+'" text-anchor="'+an+'" font-size="'+FS+'" font-weight="600" fill="var(--azg-tx)">'+esc(a)+'</text>';
    });
    o.series.forEach(function(s,k){
      var main=s.role!=='ref',pts=s.values.map(function(v,i){return pt(i,v).map(function(x){return x.toFixed(1)}).join(',')}).join(' ');
      h+='<polygon class="'+gcls(s.group||o.group||1)+'" points="'+pts+'" fill="'+(main?'var(--c)':'none')+'" fill-opacity="'+(main?.25:0)+'" stroke="'+(main?'var(--c)':'var(--azg-mu)')+'" stroke-width="'+(main?2.4:1.6)+'" stroke-dasharray="'+(main?'':'5 4')+'"/>';
    });
    svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.innerHTML=h;
    svg.setAttribute('aria-label',(o.title||'رادار')+': '+o.series.map(function(s){return s.name+' — '+s.values.map(function(v,i){return o.axes[i]+' '+fa(v)}).join('، ')}).join('؛ '));
    var lg=wrap.parentNode.querySelector('.azg-legend');
    if(!lg){lg=document.createElement('div');lg.className='azg-legend';wrap.parentNode.appendChild(lg)}
    lg.innerHTML=o.series.map(function(s){return '<span class="'+gcls(s.group||o.group||1)+'"><i style="'+(s.role==='ref'?'background:var(--azg-mu)':'')+'"></i>'+esc(s.name)+'</span>'}).join('');
  });
}

/* ═════ حبابی ═════ options: {xLabels:[…ستون‌ها از راست], yMin,yMax, xTitle,yTitle, items:[{id,label,x:ستون,y,size,group,tip}], onSelect(id)} */
function bubble(box,o){
  need(o,'items','آیتم‌ها');need(o,'xLabels','برچسب ستون‌ها');
  return mount(box,function(wrap,svg){
    var Wd=width(wrap),compact=Wd<520,H=compact?470:520,padL=14,padR=compact?40:50,padT=36,padB=54,cols=o.xLabels.length;
    var ys=o.items.map(function(i){return i.y}),yLo=o.yMin!=null?o.yMin:Math.max(0,Math.min.apply(null,ys)-1),yHi=o.yMax!=null?o.yMax:Math.max.apply(null,ys)+1;
    var pL=padL,pR=Wd-padR,pT=padT,pB=H-padB;
    function cxOf(c){return pR-(c+.5)*(pR-pL)/cols}function cyOf(v){return pB-(v-yLo)/(yHi-yLo)*(pB-pT)}
    var h='';
    for(var c=0;c<cols;c++){var x0=pR-(c+1)*(pR-pL)/cols,cw=(pR-pL)/cols;
      if(c%2===0)h+='<rect x="'+x0.toFixed(1)+'" y="'+pT+'" width="'+cw.toFixed(1)+'" height="'+(pB-pT)+'" fill="var(--azg-sf2)"/>';
      h+='<text x="'+cxOf(c).toFixed(1)+'" y="'+(pB+20)+'" text-anchor="middle" font-size="'+FS+'" fill="var(--azg-mu)">'+esc(o.xLabels[c])+'</text>'}
    for(var yv=Math.ceil(yLo);yv<=yHi;yv++){var yy=cyOf(yv);
      h+='<line x1="'+pL+'" y1="'+yy.toFixed(1)+'" x2="'+pR+'" y2="'+yy.toFixed(1)+'" stroke="var(--azg-bd)" stroke-dasharray="2 4"/>'+
         '<text x="'+(pR+8)+'" y="'+(yy+5).toFixed(1)+'" text-anchor="start" font-size="'+FS+'" fill="var(--azg-mu)">'+fa(yv)+'</text>'}
    if(o.xTitle)h+='<text x="'+(Wd/2)+'" y="'+(H-12)+'" text-anchor="middle" font-size="'+FS+'" font-weight="700" fill="var(--azg-mu)">'+esc(o.xTitle)+'</text>';
    if(o.yTitle)h+='<text x="'+(Wd-padR+2)+'" y="'+(padT-16)+'" text-anchor="start" font-size="'+FS+'" font-weight="700" fill="var(--azg-mu)">'+esc(o.yTitle)+'</text>';
    var K=compact?.8:1,nodes=o.items.map(function(s,idx){var r=Math.min(22,6+2.3*(s.size||0))*K;
      return {s:s,r:r,tx:cxOf(s.x),ty:cyOf(s.y),x:cxOf(s.x)+((idx%5)-2)*.7,y:cyOf(s.y)+((idx%3)-1)*.7}});
    for(var it=0;it<240;it++){
      for(var a=0;a<nodes.length;a++)for(var b=a+1;b<nodes.length;b++){var A=nodes[a],B=nodes[b],dx=B.x-A.x,dy=B.y-A.y,dist=Math.sqrt(dx*dx+dy*dy)||.01,min=A.r+B.r+5;
        if(dist<min){var push=(min-dist)/2,ux=dx/dist,uy=dy/dist;if(dist<.05){ux=Math.cos(a*2.4);uy=Math.sin(a*2.4)}A.x-=ux*push;A.y-=uy*push;B.x+=ux*push;B.y+=uy*push}}
      nodes.forEach(function(q){q.x+=(q.tx-q.x)*.025;q.y+=(q.ty-q.y)*.03;q.x=Math.max(pL+q.r+2,Math.min(pR-q.r-2,q.x));q.y=Math.max(pT+q.r+2,Math.min(pB-q.r-2,q.y))});
    }
    var placed=[],fs=FS,labels={};
    function hit(r1,r2){return !(r1.x2<r2.x1||r1.x1>r2.x2||r1.y2<r2.y1||r1.y1>r2.y2)}
    nodes.slice().sort(function(a,b){return b.r-a.r}).forEach(function(nd){
      var w=tw(nd.s.label,fs,700)+4,hh=fs+4,cx=nd.x,cy=nd.y,r=nd.r;
      /* در RTL: end = لبه‌ی چپ متن؛ متنی که سمت راست گره می‌نشیند به راست امتداد می‌یابد → anchor end */
      var cands=[{an:'end',x:cx+r+4,box:{x1:cx+r+3,x2:cx+r+5+w,y1:cy-hh/2,y2:cy+hh/2}},
        {an:'start',x:cx-r-4,box:{x1:cx-r-5-w,x2:cx-r-3,y1:cy-hh/2,y2:cy+hh/2}},
        {an:'middle',x:cx,y:cy-r-5,box:{x1:cx-w/2,x2:cx+w/2,y1:cy-r-5-hh+3,y2:cy-r-2}},
        {an:'middle',x:cx,y:cy+r+hh,box:{x1:cx-w/2,x2:cx+w/2,y1:cy+r+3,y2:cy+r+hh+3}}];
      for(var q=0;q<cands.length;q++){var cd=cands[q],bx=cd.box;
        if(bx.x1<pL-4||bx.x2>pR+2||bx.y1<pT-10||bx.y2>pB+2)continue;
        var bad=placed.some(function(p){return hit(p,bx)})||nodes.some(function(ot){return ot!==nd&&!(bx.x2<ot.x-ot.r||bx.x1>ot.x+ot.r||bx.y2<ot.y-ot.r||bx.y1>ot.y+ot.r)});
        if(!bad){placed.push(bx);labels[nd.s.id]={an:cd.an,x:cd.x,y:cd.y===undefined?cy+5:cd.y};break}}
    });
    nodes.forEach(function(nd){var s=nd.s,lb=labels[s.id];
      h+='<g class="azg-nd '+gcls(s.group)+'" data-id="'+esc(s.id)+'" tabindex="0" role="button" aria-label="'+esc(s.label)+'">'+
        '<circle cx="'+nd.x.toFixed(1)+'" cy="'+nd.y.toFixed(1)+'" r="'+nd.r.toFixed(1)+'" fill="var(--c)" fill-opacity=".6" stroke="var(--c)" stroke-width="1.6"/>'+
        (s.dashed?'<circle cx="'+nd.x.toFixed(1)+'" cy="'+nd.y.toFixed(1)+'" r="'+(nd.r+3.5).toFixed(1)+'" fill="none" stroke="var(--azg-mu)" stroke-dasharray="2 2"/>':'')+
        (lb?'<text x="'+lb.x.toFixed(1)+'" y="'+lb.y.toFixed(1)+'" text-anchor="'+lb.an+'" font-size="'+fs+'" font-weight="700" fill="var(--azg-tx)" stroke="var(--azg-sf)" stroke-width="3" paint-order="stroke" pointer-events="none">'+esc(s.label)+'</text>':'')+'</g>'});
    svg.setAttribute('viewBox','0 0 '+Wd+' '+H);svg.innerHTML=h;svg.setAttribute('aria-label',(o.title||'نمودار حبابی')+': '+fa(o.items.length)+' مورد');
    var byId={};o.items.forEach(function(s){byId[s.id]=s});
    hover(wrap,svg,'.azg-nd',function(g){var s=byId[g.getAttribute('data-id')];return s.tip||s.label});
    svg.querySelectorAll('.azg-nd').forEach(function(g){var id=g.getAttribute('data-id');
      g.addEventListener('click',function(){o.onSelect&&o.onSelect(id)});
      g.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();o.onSelect&&o.onSelect(id)}})});
  });
}

/* ═════ DAG ═════ options: {nodes:[{id,label,group,from:[id]}], selected, onSelect(id), layerLabel:(l)=>string} */
function dag(box,o){
  need(o,'nodes','گره‌ها');var sel=o.selected||null,api;
  api=mount(box,function(wrap,svg){
    var layer={},vis={},byId={};o.nodes.forEach(function(n){byId[n.id]=n});
    function lp(i){if(layer[i]!==undefined)return layer[i];if(vis[i]){layer[i]=0;return 0}vis[i]=1;var n=byId[i],mx=-1;
      (n.from||[]).forEach(function(f){if(byId[f]){var v=lp(f);if(v>mx)mx=v}});layer[i]=mx+1;delete vis[i];return layer[i]}
    o.nodes.forEach(function(n){lp(n.id)});
    var maxL=0;for(var k in layer)if(layer[k]>maxL)maxL=layer[k];
    var by=[];for(var l=0;l<=maxL;l++)by[l]=[];o.nodes.forEach(function(n){by[layer[n.id]].push(n)});
    by.forEach(function(a){a.sort(function(x,y){return (x.group||0)-(y.group||0)})});
    var avail=Math.max(200,Math.floor(wrap.clientWidth-12)),L=maxL+1,padX=14,boxH=44,gapY=12,gapX=34;
    var boxW=Math.max(104,Math.min(160,Math.floor((avail-padX*2)/L)-gapX)),W=Math.max(avail,padX*2+L*(boxW+gapX)-gapX);
    var maxIn=Math.max.apply(null,by.map(function(a){return a.length})),top=40,H=top+maxIn*(boxH+gapY)+10,colW=(W-padX*2)/L,pos={};
    svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.style.width=W>avail?W+'px':'';
    var id1=uid(),id2=uid();
    var h='<defs><marker id="'+id1+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--azg-mu)"/></marker>'+
      '<marker id="'+id2+'" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="9" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--azg-ac)"/></marker></defs>';
    for(var l2=0;l2<=maxL;l2++){var lx=W-padX-(l2+.5)*colW;
      h+='<text x="'+lx.toFixed(1)+'" y="24" text-anchor="middle" font-size="'+FS+'" font-weight="700" fill="var(--azg-mu)">'+esc(o.layerLabel?o.layerLabel(l2):(l2===0?'ریشه‌ها':'لایه‌ی '+fa(l2)))+'</text>';
      if(l2%2===0)h+='<rect x="'+(W-padX-(l2+1)*colW+2).toFixed(1)+'" y="32" width="'+(colW-4).toFixed(1)+'" height="'+(H-38)+'" rx="14" fill="var(--azg-sf2)" opacity=".7"/>'}
    by.forEach(function(arr,ly){var sy=top+(maxIn-arr.length)*(boxH+gapY)/2;
      arr.forEach(function(n,j){var x=W-padX-(ly+1)*colW+(colW-boxW)/2,y=sy+j*(boxH+gapY);pos[n.id]={x:x,y:y,cx:x+boxW/2,cy:y+boxH/2}})});
    o.nodes.forEach(function(n){(n.from||[]).forEach(function(f){if(!pos[f]||!pos[n.id])return;
      var a=pos[f],b=pos[n.id],on=(sel===n.id||sel===f),x1=a.x,x2=b.x+boxW,mx=(x1+x2)/2;
      h+='<path d="M'+x1.toFixed(1)+' '+a.cy.toFixed(1)+' C'+mx.toFixed(1)+' '+a.cy.toFixed(1)+' '+mx.toFixed(1)+' '+b.cy.toFixed(1)+' '+(x2+2).toFixed(1)+' '+b.cy.toFixed(1)+'" fill="none" stroke="'+(on?'var(--azg-ac)':'var(--azg-mu)')+'" stroke-width="'+(on?2.2:1.2)+'" opacity="'+(on?.95:(sel?.22:.5))+'" marker-end="url(#'+(on?id2:id1)+')"/>'})});
    o.nodes.forEach(function(n){var p=pos[n.id],me=sel===n.id,fs=FS;
      var lines=wrapPx(n.label,fs,boxW-14,2,700);
      h+='<g class="azg-nd '+gcls(n.group)+'" data-id="'+esc(n.id)+'" tabindex="0" role="button" aria-label="'+esc(n.label)+'">'+
        '<rect x="'+p.x.toFixed(1)+'" y="'+p.y.toFixed(1)+'" width="'+boxW+'" height="'+boxH+'" rx="10" fill="'+(me?'var(--c)':'var(--cs)')+'" stroke="var(--c)" stroke-width="'+(me?2.5:1.5)+'"/>'+
        '<text text-anchor="middle" font-size="'+fs+'" font-weight="700" fill="'+(me?'var(--azg-on)':'var(--azg-tx)')+'">'+tsp(lines,p.cx,p.y+boxH/2+4.5-(lines.length-1)*8,16)+'</text></g>'});
    svg.innerHTML=h;svg.setAttribute('aria-label',(o.title||'گراف وابستگی')+': '+fa(L)+' لایه، '+fa(o.nodes.length)+' گره');
    svg.querySelectorAll('.azg-nd').forEach(function(g){var id=g.getAttribute('data-id');
      g.addEventListener('click',function(){sel=sel===id?null:id;api.redraw();o.onSelect&&o.onSelect(sel)});
      g.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();g.dispatchEvent(new Event('click'))}})});
  });
  return api;
}

/* ═════ گانت ═════ options: {steps:[{label,duration,confirm}], unit:'هفته', provenance:'source'|'estimate', source:'مسیر یا نام منبع'}
   مدت هر گام باید از ورودی بیاید؛ حدس خودکار از روی نام گام وجود ندارد. provenance=estimate → هشدار ⚠︎ خودکار. */
function gantt(box,o){
  need(o,'steps','گام‌ها');need(o,'provenance','منشأ مدت‌ها (source یا estimate)');
  o.steps.forEach(function(s,i){if(typeof s.duration!=='number'||!(s.duration>0))throw new Error('AZG: مدت گام '+(i+1)+' عدد مثبت لازم دارد؛ حدس ماشینی مجاز نیست')});
  var unit=o.unit||'هفته';
  var api=mount(box,function(wrap,svg){
    var avail=width(wrap),n=o.steps.length,compact=avail<560,padX=12,top=36,durs=o.steps.map(function(s){return s.duration});
    var total=durs.reduce(function(a,b){return a+b},0),labelW=compact?0:Math.max(150,Math.min(250,Math.round(avail*.3)));
    var chartR=avail-padX-labelW-(compact?6:16),chartL=padX+16,ticks=Math.ceil(total);
    var weekW=Math.min(compact?64:110,(chartR-chartL-10)/Math.max(ticks,1));
    function xw(w){return chartR-w*weekW}
    var rows=[],cur=top;
    o.steps.forEach(function(s,k){var lines=wrapPx(s.label,FS,compact?avail-padX*2-34:labelW-38,compact?2:3,600),rh=compact?lines.length*18+38:Math.max(50,lines.length*18+16);
      rows.push({k:k,lines:lines,y:cur,h:rh});cur+=rh});
    var H=cur+14,gid=uid();svg.setAttribute('viewBox','0 0 '+avail+' '+H);
    var h='';
    rows.forEach(function(r,k){if(k%2===0)h+='<rect x="'+padX+'" y="'+r.y+'" width="'+(avail-padX*2)+'" height="'+r.h+'" rx="10" fill="var(--azg-sf2)"/>'});
    var skip=weekW<26?2:1;
    for(var w=0;w<=ticks;w++){var x=xw(w);
      h+='<line x1="'+x.toFixed(1)+'" y1="'+(top-10)+'" x2="'+x.toFixed(1)+'" y2="'+(H-10)+'" stroke="var(--azg-bd)" stroke-dasharray="2 4"/>';
      if(w%skip===0)h+='<text x="'+x.toFixed(1)+'" y="'+(top-16)+'" text-anchor="middle" font-size="'+FS+'" fill="var(--azg-mu)">'+fa(w)+'</text>'}
    var acc=0;
    rows.forEach(function(r){var k=r.k,s=o.steps[k],d=s.duration,mid=r.y+(compact?r.h-16:r.h/2),bx=avail-padX-12,by=compact?r.y+16:r.y+r.h/2;
      h+='<g class="azg-g1"><circle cx="'+bx+'" cy="'+by+'" r="12" fill="var(--cs)" stroke="var(--c)" stroke-width="1.5"/><text x="'+bx+'" y="'+(by+5)+'" text-anchor="middle" font-size="'+FS+'" font-weight="800" fill="var(--azg-tx)">'+fa(k+1)+'</text></g>';
      h+='<text font-size="'+FS+'" font-weight="600" fill="var(--azg-tx)">'+tsp(r.lines,avail-padX-32,(compact?r.y+20:r.y+r.h/2-(r.lines.length-1)*9+5),18)+'</text>';
      var xr=xw(acc)-2,xl=xw(acc+d)+2,bw=Math.max(14,xr-xl);
      h+='<rect class="azg-bar azg-g1" tabindex="0" data-k="'+k+'" x="'+(xr-bw).toFixed(1)+'" y="'+(mid-12)+'" width="'+bw.toFixed(1)+'" height="24" rx="7" fill="var(--c)"/>';
      if(bw>=44)h+='<text x="'+(xr-bw/2).toFixed(1)+'" y="'+(mid+5)+'" text-anchor="middle" font-size="'+FS+'" font-weight="700" fill="var(--azg-on)" pointer-events="none">'+dn(d)+(bw>=84?' '+esc(unit):'')+'</text>';
      if(s.confirm){var cx=xr-bw;h+='<polygon class="azg-g2" points="'+cx.toFixed(1)+','+(mid-9)+' '+(cx+9).toFixed(1)+','+mid+' '+cx.toFixed(1)+','+(mid+9)+' '+(cx-9).toFixed(1)+','+mid+'" fill="var(--c)" stroke="var(--azg-sf)" stroke-width="1.5"/>'}
      acc+=d});
    svg.innerHTML=h;
    var conf=o.steps.filter(function(s){return s.confirm}).length;
    svg.setAttribute('aria-label',(o.title||'گانت')+': '+fa(n)+' گام، مجموع '+fa(total)+' '+unit+'، '+fa(conf)+' نقطه‌ی تأیید');
    hover(wrap,svg,'.azg-bar',function(el){var s=o.steps[+el.getAttribute('data-k')];return s.label+' · '+dn(s.duration)+' '+unit+(s.confirm?' — تأیید دارد':'')});
    var note=wrap.parentNode.querySelector('.azg-note');
    if(!note){note=document.createElement('p');note.className='azg-note';wrap.parentNode.appendChild(note)}
    note.textContent=(o.provenance==='estimate'?'⚠︎ مدت‌ها تخمین‌اند و تعهد نیستند. ':'')+'مجموع: '+fa(total)+' '+unit+' · '+fa(conf)+' نقطه‌ی تأیید'+(o.source?' · منبع: '+o.source:'');
  });
  return api;
}

/* ═════ سویی‌لاین ═════ options: {lanes:[{id,label,group}], steps:[{label,lane,confirm}], provenance, source}  مسئول هر گام از ورودی می‌آید. */
function swim(box,o){
  need(o,'lanes','مسیرها');need(o,'steps','گام‌ها');need(o,'provenance','منشأ مسئول‌ها (source یا estimate)');
  var ids={};o.lanes.forEach(function(l){ids[l.id]=1});o.steps.forEach(function(s,i){if(!ids[s.lane])throw new Error('AZG: مسیر گام '+(i+1)+' نامعتبر است؛ مسئول حدس زده نمی‌شود')});
  return mount(box,function(wrap,svg){
    var avail=width(wrap),n=o.steps.length,lanes=o.lanes,padX=12,vertical=avail<560,pos=[],h='',W=avail,H,gid=uid();
    var defs='<defs><marker id="'+gid+'" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="8" markerHeight="8" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0 L10 5 L0 10 z" fill="var(--azg-mu)"/></marker></defs>';
    function li(k){for(var i=0;i<lanes.length;i++)if(lanes[i].id===o.steps[k].lane)return i;return 0}
    if(!vertical){
      var labelW=92,gap=30,boxH=64,laneH=96,tp=8,boxW=Math.max(108,Math.min(150,Math.floor((avail-padX*2-labelW-14)/n)-gap));
      W=Math.max(avail,padX*2+labelW+14+n*(boxW+gap)-gap);H=tp+lanes.length*laneH+6;
      lanes.forEach(function(l,i){var y=tp+i*laneH;
        h+='<g class="'+gcls(l.group||i+1)+'"><rect x="'+padX+'" y="'+y+'" width="'+(W-padX*2)+'" height="'+(laneH-8)+'" rx="14" fill="var(--c)" fill-opacity=".09" stroke="var(--c)" stroke-opacity=".3"/></g>'+
           '<text x="'+(W-padX-labelW/2)+'" y="'+(y+(laneH-8)/2+5)+'" text-anchor="middle" font-size="'+FS+'" font-weight="800" fill="var(--azg-tx)">'+esc(l.label)+'</text>'});
      o.steps.forEach(function(s,k){var i=li(k);pos.push({x:W-padX-labelW-14-k*(boxW+gap)-boxW,y:tp+i*laneH+(laneH-8-boxH)/2,w:boxW,h:boxH})});
    }else{
      var colW=(avail-padX*2)/lanes.length,hd=38,cur=hd+10;
      o.steps.forEach(function(s,k){var bw=colW-12,lines=wrapPx(s.label,FS,bw-16,3),bh=Math.max(50,lines.length*17+28),i=li(k);
        pos.push({x:avail-padX-(i+1)*colW+6,y:cur,w:bw,h:bh,lines:lines});cur+=bh+26});
      H=cur-8;
      lanes.forEach(function(l,i){var x=avail-padX-(i+1)*colW+2;
        h+='<g class="'+gcls(l.group||i+1)+'"><rect x="'+x+'" y="2" width="'+(colW-4)+'" height="'+(H-4)+'" rx="14" fill="var(--c)" fill-opacity=".08" stroke="var(--c)" stroke-opacity=".28"/></g>'+
           '<text x="'+(x+(colW-4)/2)+'" y="26" text-anchor="middle" font-size="'+FS+'" font-weight="800" fill="var(--azg-tx)">'+esc(l.label)+'</text>'})}
    for(var k=0;k<n-1;k++){var a=pos[k],b=pos[k+1],d;
      if(!vertical){var x1=a.x,y1=a.y+a.h/2,x2=b.x+b.w,y2=b.y+b.h/2,mx=(x1+x2)/2;d='M'+x1+' '+y1+' C'+mx+' '+y1+' '+mx+' '+y2+' '+x2+' '+y2}
      else{var ax=a.x+a.w/2,ay=a.y+a.h,bx=b.x+b.w/2,by=b.y,my=(ay+by)/2;d='M'+ax+' '+ay+' C'+ax+' '+my+' '+bx+' '+my+' '+bx+' '+by}
      h+='<path d="'+d+'" fill="none" stroke="var(--azg-mu)" stroke-width="1.4" marker-end="url(#'+gid+')"/>'}
    o.steps.forEach(function(s,k){var p=pos[k],lines=p.lines||wrapPx(s.label,FS,p.w-40,2);
      h+='<g class="'+gcls(lanes[li(k)].group||li(k)+1)+'"><rect class="azg-box" tabindex="0" data-k="'+k+'" x="'+p.x.toFixed(1)+'" y="'+p.y.toFixed(1)+'" width="'+p.w.toFixed(1)+'" height="'+p.h+'" rx="10" fill="var(--azg-sf)" stroke="var(--c)" stroke-width="1.5"/></g>'+
        '<text text-anchor="middle" font-size="'+FS+'" fill="var(--azg-tx)" pointer-events="none">'+tsp(lines,p.x+p.w/2,p.y+p.h/2-(lines.length-1)*9+7,18)+'</text>'+
        '<circle cx="'+(p.x+p.w-14).toFixed(1)+'" cy="'+p.y.toFixed(1)+'" r="11" fill="var(--azg-sf2)" stroke="var(--azg-mu)"/><text x="'+(p.x+p.w-14).toFixed(1)+'" y="'+(p.y+5).toFixed(1)+'" text-anchor="middle" font-size="'+FS+'" font-weight="800" fill="var(--azg-tx)">'+fa(k+1)+'</text>'+
        (s.confirm?'<polygon points="'+(p.x+14)+','+(p.y-10)+' '+(p.x+24)+','+p.y+' '+(p.x+14)+','+(p.y+10)+' '+(p.x+4)+','+p.y+'" fill="var(--azg-ac)" stroke="var(--azg-sf)" stroke-width="1.5"/>':'')});
    svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.style.width=W>avail?W+'px':'';svg.innerHTML=defs+h;
    svg.setAttribute('aria-label',(o.title||'سویی‌لاین')+': '+fa(n)+' گام در '+fa(lanes.length)+' مسیر');
    hover(wrap,svg,'.azg-box',function(el){var s=o.steps[+el.getAttribute('data-k')];return s.label+' · '+lanes[li(+el.getAttribute('data-k'))].label});
    var note=wrap.parentNode.querySelector('.azg-note');
    if(!note){note=document.createElement('p');note.className='azg-note';wrap.parentNode.appendChild(note)}
    note.textContent=(o.provenance==='estimate'?'⚠︎ مسئول گام‌ها حدس است و باید تأیید شود. ':'')+(o.source?'منبع: '+o.source:'');
  });
}

/* ═════ ریبون گام‌ها ═════ options: {steps:[{label,confirm}], group} (DOM، بدون SVG) */
function ribbon(box,o){
  need(o,'steps','گام‌ها');box.classList.add('azg');
  box.innerHTML='<ol class="azg-rib '+gcls(o.group||1)+'" aria-label="'+esc(o.title||'گام‌ها')+'">'+o.steps.map(function(s,i){return '<li class="'+(s.confirm?'conf':'')+'"><b>'+fa(i+1)+'</b>'+esc(s.label)+'</li>'}).join('')+'</ol>';
  return {redraw:function(){}};
}
/* ═════ حلقه‌ی پیشرفت ═════ options: {done,total,label,group}؛ done و total عدد واقعی‌اند. */
function ring(box,o){
  need(o,'done','تعداد انجام‌شده');need(o,'total','کل');box.classList.add('azg');
  var r=30,c=2*Math.PI*r,p=o.total?Math.min(1,o.done/o.total):0;
  box.innerHTML='<svg viewBox="0 0 76 76" width="76" height="76" role="img" class="'+gcls(o.group||1)+'" aria-label="'+esc((o.label||'پیشرفت')+': '+fa(o.done)+' از '+fa(o.total))+'">'+
    '<circle cx="38" cy="38" r="'+r+'" fill="none" stroke="var(--azg-sf2)" stroke-width="8"/>'+
    '<circle cx="38" cy="38" r="'+r+'" fill="none" stroke="var(--c)" stroke-width="8" stroke-linecap="round" stroke-dasharray="'+(c*p).toFixed(1)+' '+c.toFixed(1)+'" transform="rotate(-90 38 38)"/>'+
    '<text x="38" y="44" text-anchor="middle" font-size="'+FS+'" font-weight="800" fill="var(--azg-tx)">'+fa(o.done)+'/'+fa(o.total)+'</text></svg>';
  return {redraw:function(){}};
}

global.AZG={radar:radar,bubble:bubble,dag:dag,gantt:gantt,swim:swim,ribbon:ribbon,ring:ring,util:{fa:fa,esc:esc,tw:tw,wrapPx:wrapPx,gcls:gcls}};
})(window);
