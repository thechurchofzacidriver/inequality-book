import re,html,markdown,json,os,shutil,glob
exec(open('book.py').read().split("out=[];")[0])
from fix import *
from seo import head_seo
O='/mnt/user-data/outputs/book-v02/'; shutil.rmtree(O,ignore_errors=True); os.makedirs(O+'assets')
shutil.copy('/tmp/fan/graphs/azgraphs.css',O+'assets/'); shutil.copy('/tmp/fan/graphs/azgraphs.js',O+'assets/')
shutil.copy('og.png',O+'assets/og.png')
shutil.copy(glob.glob('nm/**/Vazirmatn*wght*.woff2',recursive=True)[0],O+'assets/vazirmatn.woff2')
dig=lambda s:int(s.translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹','0123456789')))
def fanum(n): return str(n).translate(fa)
def clean_ref(x):
    for a,b in [(r'؛ فایل ذخیره‌شدهٔ کاربر|\(متن تلفیقی؛ فایل ذخیره‌شدهٔ کاربر\)',None),
      (r'متن قانون حفظ کاربری \(پوشهٔ مالیات\)','متن قانون حفظ کاربری'),(r'\(پوشهٔ مالیات؛ PDF اسکن‌شده\)','(PDF اسکن‌شده)'),
      (r' ?\(فایل (htm )?پوشهٔ مالیات\)',''),(r'؛ فایل 97933_orig\.pdf، ص ۷','؛ ص ۷'),(r' ?\(فایل ۸۹۱۸۳۹\.pdf، کاربر\)',''),
      (r' ?\(متن ذخیره‌شدهٔ کاربر\)',''),(r'؛ متن ذخیره‌شدهٔ کاربر',''),(r' ?\(فایل کاربر\)',''),(r'صفحهٔ ذخیره‌شدهٔ کاربر: ',''),
      (r' ?فایل ارائه‌شده از کاربر؛ ','' ),(r' ?متن در فایل ارائه‌شده از کاربر دیده شد؛',''),(r' در فایل ارائه‌شده از کاربر دیده شد؛','؛'),
      (r' ?«year» سال چاپ منبع است( نه سال اصل)?؛',''),(r'CF02 حل شد: ','' ),(r'search-log','جست‌وجوی نویسنده'),
      (r'محاسبهٔ اقساط برابر از LN-01 ','محاسبهٔ اقساط برابر '),(r'محاسبهٔ مؤلف از تعریف C-86','محاسبهٔ مؤلف'),
      (r'محاسبه(ٔ مؤلف)? از (C|LN)-\d+( (و )?(C|LN)-\d+)*( و (?=شاخص))?:?',"محاسبهٔ مؤلف؛ " ),(r'^ارجاع: C-56 / C-11$','ارجاع: محاسبهٔ مؤلف'),
      (r'، خوانده‌شده با ابزار استخراج متن',''),(r'هنوز مکش نشده','هنوز استخراج نشده'),(r'اعتبار فعلی بررسی شود','اعتبار فعلی بررسی نشده'),
      (r'شمارهٔ ماده و اعتبار','شمارهٔ ماده و اعتبار'),(r' و متن همین را می‌گوید','')]:
        if b is None: x=x.replace('(متن تلفیقی؛ فایل ذخیره‌شدهٔ کاربر)','(متن تلفیقی)').replace('؛ فایل ذخیره‌شدهٔ کاربر','')
        else: x=re.sub(a,b,x)
    x=re.sub(r' ?\(پوشهٔ مالیات\)','',x); x=re.sub(r'؛ فایل ذخیره‌شدهٔ کاربر','',x)
    return x.replace('؛ ؛','؛').replace('؛ )',')')
PAGES=[(k+'.html',fn,k,lab) for fn,k,lab in F]
data={}
def parse(fn,k,lab):
    s=travel(open(D+fn+'.md',encoding='utf-8').read().replace('<!--role:appendix-->',''))
    body,_,src=s.partition('\n**منابع**')
    L=body.strip().split('\n'); title=L.pop(0).lstrip('# ').strip()
    while L and not L[0].strip(): L.pop(0)
    if L and re.match(r'^\*[^*].*\*$',L[0]): L.pop(0)
    L=[l for l in L if not l.startswith('> گام این فصل')]
    body='\n'.join(L).strip(); body=re.sub(r'^(---\s*\n\s*)+','',body); body=re.sub(r'(\n\s*---)+\s*$','',body.strip())
    defs={};cur=None
    for l in src.split('\n'):
        m=re.match(r'^\[([۰-۹]+)(⚑?)\]\s*(.*)',l)
        if m: cur=dig(m[1]); defs[cur]=[m[1],m[2],[clean_ref(m[3])]]
        elif cur and l.startswith('    '):
            if not l.strip().startswith('‹'): defs[cur][2].append(clean_ref(l.strip().replace('ي','ی') if False else l.strip()))
        elif l.strip(): cur=None
    t=title.replace(lab+': ','').replace(lab+'؛ ','')
    return t,body,defs
def render(body,k,defs):
    h=markdown.markdown(body,extensions=['tables']).replace('<hr />','')
    def ref(m):
        assert dig(m[1]) in defs
        return f'<sup><a class="{"fl" if m[2] else "fn"}" href="#{k}-f{dig(m[1])}">{m[1]}{m[2]}</a></sup>'
    h=re.sub(r'\[([۰-۹]+)(⚑?)\]',ref,h)
    h=re.sub(r'<p>((?:(?!</p>).)*?⚑(?:(?!</p>).)*)</p>',r'<div class="flag"><b>⚑ نیازمند تأیید</b><p>\1</p></div>',h,flags=re.S)
    return h.replace('<table>','<div class="tw"><table>').replace('</table>','</table></div>')
def rows(tbl): return [[c.strip() for c in l.strip().strip('|').split('|')] for l in tbl if '---' not in l]
def tables(sec):
    out=[];cur=[]
    for l in sec.split('\n')+['']:
        if l.startswith('|'):cur.append(l)
        elif cur: out.append(rows(cur));cur=[]
    return out
def dag(table,k,defs):
    hd=table[0];pi=hd.index('پیش‌نیاز');nodes=[];ext={};full={}
    for r in table[1:]:
        i=dig(r[0]);pre=r[pi];fr=[]
        for part in pre.split('؛'):
            part=part.strip()
            if re.fullmatch(r'[۰-۹]+(( و |، ?)[۰-۹]+)*( تا [۰-۹]+)?',part):
                if ' تا ' in part: a,b=[dig(x) for x in re.findall('[۰-۹]+',part)][-2:];fr+=[f's{x}' for x in range(a,b+1)]
                else: fr+=[f's{dig(x)}' for x in re.findall('[۰-۹]+',part)]
            elif part not in('—',''):
                part=re.sub(r'\[[۰-۹⚑]+\]','',part)
                e=ext.setdefault(part,f'e{len(ext)}');fr.append(e)
        nodes.append({'id':f's{i}','label':'گام '+r[0],'group':1,'from':fr});full[f's{i}']='گام '+r[0]+': '+re.sub(r'\[[۰-۹⚑]+\]','',r[1])
    for t,e in ext.items(): nodes.insert(0,{'id':e,'label':t,'group':2,'from':[]});full[e]='پیش‌نیاز بیرونی: '+t
    return {'nodes':nodes,'full':full}
def graphbox(gid,q,note): return f'<figure class="graph" id="{gid}"><figcaption>{q}</figcaption><div class="g"></div><p class="gn" aria-live="polite">{note}</p></figure>'
def cards(table,k,defs):
    hd=table[0];c=''
    for r in table[1:]:
        c+='<li><b>'+hd[0]+' '+r[0]+'</b><p>'+render(r[1],k,defs)[3:-4]+'</p><dl>'+''.join(f'<dt>{hd[j]}</dt><dd>{render(r[j],k,defs)[3:-4]}</dd>' for j in range(2,len(hd)))+'</dl></li>'
    return f'<div class="rail"><div class="rb"><button data-d="1" aria-label="کارت قبلی">→</button><span>کارت‌ها را ورق بزنید</span><button data-d="-1" aria-label="کارت بعدی">←</button></div><ol tabindex="0">{c}</ol></div>'
def bars(items,mx,unit):
    return '<ul class="bars">'+''.join(f'<li><span>{n}</span><i><u style="inline-size:{v/mx*100:.1f}%"></u></i><b>{t}{unit}</b></li>' for n,v,t in items)+'</ul>'
fv=lambda s:float(re.sub(r'\[.*','',s).translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹','0123456789')))
gmap=[]
def build(fn,k,lab):
    t,body,defs=parse(fn,k,lab)
    parts=re.split(r'(?m)^(?=## |### کادر|### پیوست فصل)',body)
    sheets=[]
    for n,p in enumerate([p for p in parts if p.strip()]):
        m=re.match(r'^#{2,3} (.*)\n',p); head=m[1] if m else ''; txt=p[m.end():] if m else p
        txt=re.sub(r'(\n\s*---)+\s*$','',txt.rstrip())
        cls='iran' if re.match('آیینه(ٔ|\u200c?ی) ایران',head) else 'dark' if head.startswith('سخت‌ترین') else 'kadr' if head.startswith('کادر') else ''
        sid=f's{n}'; extra=''
        h=render(txt,k,defs)
        tb=tables(txt)
        if cls=='kadr':
            for x in tb:
                if 'پیش‌نیاز' in x[0]:
                    data['dag-'+k]=dag(x,k,defs)
                    h=re.sub(r'<div class="tw"><table>.*?</table></div>',lambda m:cards(x,k,defs),h,count=1,flags=re.S)
                    q='در کادر '+lab+' کدام گام به کدام بسته است؟'
                    extra=graphbox('dag-'+k,q,'برای خواندن متن هر گام، روی آن بزنید.');gmap.append((q,k,lab,'dag-'+k,sid))
        if k=='ch1' and head.startswith('پیوست فصل'):
            x=tb[0];q='جینی درآمد و جینی ثروت چقدر فاصله دارند؟'
            extra='<figure class="graph" id="gini"><figcaption>'+q+'</figcaption><h3>درآمد (مقیاس ۰ تا ۱۰۰)</h3>'+bars([(r[0],fv(r[1]),re.sub(r'\[.*','',r[1])) for r in x[1:]],100,'')+'<h3>ثروت، برآورد (مقیاس ۰ تا ۱)</h3>'+bars([(r[0],fv(r[2]),re.sub(r'\[.*','',r[2])) for r in x[1:]],1,'')+'<p class="gn">داده: جدول همین بخش، ۲۰۲۵.</p></figure>';gmap.append((q,k,lab,'gini',sid))
        if k=='ch2' and tb:
            for x in tb:
                if x[0][:2]==['کشور','سنجه']:
                    rs=[r for r in x[1:] if 'نفر در کیلومترمربع' in r[1]]
                    it=[(r[0],fv(re.search('[۰-۹]+',r[1])[0]),re.search('[۰-۹]+',r[1])[0]) for r in rs];q='تراکم جمعیت ایران، هلند و ژاپن چقدر فرق دارد؟'
                    extra+='<figure class="graph" id="density"><figcaption>'+q+'</figcaption>'+bars(it,max(i[1] for i in it),' نفر')+'<p class="gn">حدود نفر در کیلومترمربع؛ از جدول همین بخش. سنگاپور و مصر با سنجهٔ دیگری آمده‌اند و در نمودار نیستند.</p></figure>';gmap.append((q,k,lab,'density',sid))
        if k=='ch5' and head.startswith('سه راه'):
            for v in('۴۴.۷','۲۹.۴','۱۵.۳'): assert v in txt
            q='مردم هنگ‌کنگ در چه خانه‌ای زندگی می‌کنند؟'
            extra='<figure class="graph" id="hk"><figcaption>'+q+'</figcaption>'+bars([('مسکن عمومی',44.7,'۴۴.۷'),('خانهٔ اجاره‌ای',29.4,'۲۹.۴'),('خرید با یارانه',15.3,'۱۵.۳')],100,' درصد')+'<p class="gn">درصد مردم؛ از متن همین بخش. دسته‌های دیگر در متن نیامده‌اند.</p></figure>';gmap.append((q,k,lab,'hk',sid))
        sheets.append((sid,cls,head,h+extra))
    return t,sheets,defs
built=[(f,k,lab)+build(fn,k,lab) for f,fn,k,lab in PAGES]
order=[('index.html','صفحهٔ اول')]+[(b[0],b[2] if b[2]==b[3] else b[2]+'؛ '+b[3]) for b in built]
def shell(i,title,content):
    pv=order[i-1] if i>0 else None; nx=order[i+1] if i+1<len(order) else None
    def a(x,txt,c): return f'<a class="{c}" href="{x[0]}" title="{x[1]}">{txt}</a>' if x else f'<span class="{c} off" aria-disabled="true">{txt}</span>'
    def item(j,f,n):
        link=f'<a href="{f}"{" aria-current=page" if j==i else ""}>{n}</a>'
        s=[(x,h) for x,c,h,_ in built[j-1][4] if h] if j else []
        if not s: return f'<li>{link}</li>'
        ol=''.join(f'<li><a href="{"" if j==i else f}#{x}"{" data-jump" if j==i else ""}>{h}</a></li>' for x,h in s)
        return f'<li class="br">{link}<details{" open" if j==i else ""}><summary aria-label="بخش‌های {n}"></summary><ol>{ol}</ol></details></li>'
    menu=''.join(item(j,f,n) for j,(f,n) in enumerate(order))
    hdr=f'<header class="top"><a class="home" href="index.html">صفحهٔ اول</a>{a(pv,"→ قبلی","prev")}<details><summary>فهرست</summary><ol>{menu}</ol></details>{a(nx,"بعدی ←","next")}<i id="prog" aria-hidden="true"></i></header>'
    ftr='<footer class="bottom"><nav>'+(f'<a class="prev" href="{pv[0]}"><small>→ صفحهٔ قبل</small>{pv[1]}</a>' if pv else '<span></span>')+'<a href="index.html"><small>بازگشت</small>صفحهٔ اول</a>'+(f'<a class="next" href="{nx[0]}"><small>صفحهٔ بعد ←</small>{nx[1]}</a>' if nx else '<span></span>')+'</nav><p>نشان ⚑ یعنی مورد هنوز نیازمند تأیید است.</p></footer>'
    seo_m,seo_ld=head_seo(order[i][0],title,content)
    return f'<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover"><meta name="theme-color" content="#006D77"><title>{title}</title>{seo_m}<link rel="stylesheet" href="assets/azgraphs.css"><link rel="stylesheet" href="assets/book.css">{seo_ld}</head><body data-theme="light">{hdr}<main>{content}</main>{ftr}<button id="up" type="button" hidden>↑ بالا</button><dialog id="note" aria-label="منبع"><div></div><form method="dialog"><button>بستن</button></form></dialog><script src="assets/azgraphs.js"></script><script src="assets/data.js"></script><script src="assets/book.js"></script></body></html>'
for i,(f,k,lab,t,sheets,defs) in enumerate(built,1):
    kick=f'<small>{lab}</small>' if t!=lab else ''
    toc=''.join(f'<li><a href="#{s}" data-jump>{h}</a></li>' for s,c,h,_ in sheets if h)
    c=f'<section class="sheet hero">{kick}<h1>{t}</h1>'+(f'<ol class="in">{toc}</ol>' if toc else '')+''+(f'<a class="cue" href="#{sheets[0][0]}">پایین بکشید و بخوانید <span aria-hidden="true">↓</span></a>' if sheets else '')+'</section>'
    for s,cl,h,body in sheets: c+=f'<section class="sheet {cl}" id="{s}"><div class="col">'+(f'<h2>{h}</h2>' if h else '')+body+'</div></section>'
    if defs:
        c+='<section class="sheet src" id="sources"><div class="col"><details><summary>منابع این صفحه ('+fanum(len(defs))+')</summary>'+''.join(f'<details id="{k}-f{n}"><summary><b>[{d}{fl}]</b> {html.escape(ls[0],quote=False)}</summary><p>'+'<br>'.join(link(html.escape(x,quote=False)) for x in ls[1:])+'</p></details>' for n,(d,fl,ls) in defs.items())+'</details></div></section>'
    open(O+f,'w').write(shell(i,t,c))
ART='<svg class="scene" viewBox="0 0 420 300" aria-hidden="true" focusable="false"><circle cx="318" cy="70" r="46" fill="#FFC145"/><path d="M8 214c34-66 112-92 178-58 44-46 150-40 196 22 34 46 30 96-14 108-96 26-262 24-336-4C0 270-10 248 8 214Z" fill="#A8EBDD"/><g fill="#fff"><rect x="74" y="164" width="74" height="70" rx="16"/><rect x="176" y="142" width="86" height="92" rx="18"/><rect x="288" y="180" width="64" height="56" rx="14"/></g><g fill="#FF5A5F"><path d="M62 176 99 136q12-12 24 0l37 40q6 10-8 10H70q-14 0-8-10Z"/><path d="M279 192 308 160q12-12 24 0l29 32q6 10-8 10h-66q-14 0-8-10Z"/></g><path d="M163 155 207 110q12-12 24 0l44 45q6 11-8 11h-96q-14 0-8-11Z" fill="#FFC145"/><g fill="#073737"><rect x="99" y="198" width="24" height="36" rx="11"/><rect x="206" y="192" width="26" height="42" rx="12"/><rect x="310" y="208" width="20" height="28" rx="9"/><rect x="190" y="164" width="18" height="18" rx="6"/><rect x="230" y="164" width="18" height="18" rx="6"/></g><g stroke="#073737" stroke-width="7" stroke-linecap="round"><path d="M44 236v-30M381 240v-34M268 250v-22"/></g><g fill="#00A38C"><circle cx="44" cy="196" r="24"/><circle cx="381" cy="192" r="27"/><circle cx="268" cy="220" r="17"/></g></svg>'
cover='<section class="sheet hero cover"><div class="covin"><div class="covtx"><small>کتاب تطبیقی با آیینهٔ ایران</small><h1>نابرابری، زمین، مسکن، مالیات</h1><p>چرا زحمت ما فقیرمان می‌کند؟</p><a class="cta" href="pre.html">خواندن را آغاز کنید</a></div>'+ART+'</div><a class="cue" href="#toc">فهرست فصل‌ها پایین‌تر است <span aria-hidden="true">↓</span></a></section>'
def secs(f,sh):
    li=''.join(f'<li><a href="{f}#{s}">{h}</a></li>' for s,c,h,_ in sh if h)
    return f'<details class="secs" open><summary>بخش‌ها</summary><ol>{li}</ol></details>' if li else ''
toc='<section class="sheet" id="toc"><div class="col"><h2>فهرست</h2><ol class="cards">'+''.join(f'<li><a href="{f}"><small>{lab}</small>{t if t!=lab else ""}</a>{secs(f,sh)}</li>' for f,k,lab,t,sh,_ in built)+'</ol></div></section>'
gm='<section class="sheet iran" id="graphs"><div class="col"><h2>نقشهٔ گراف‌ها</h2><ul class="gmap">'+''.join(f'<li><a href="{k}.html#{g}"><small>{lab}</small>{q}</a></li>' for q,k,lab,g,s in gmap)+'</ul></div></section>'
open(O+'index.html','w').write(shell(0,'نابرابری، زمین، مسکن، مالیات',cover+toc+gm))
open(O+'assets/data.js','w').write('window.BOOK='+json.dumps(data,ensure_ascii=False))
shutil.copy('book.css',O+'assets/');shutil.copy('book.js',O+'assets/')
print(len(gmap),[(g[2],g[3]) for g in gmap])

for f in glob.glob(O+'*.html')+[O+'assets/data.js']:
    t=ortho(open(f).read()); open(f,'w').write(t); assert 'سفر نمی‌کند' not in t
import os
M='/mnt/user-data/outputs/md-v2/'; shutil.rmtree(M,ignore_errors=True); os.makedirs(M)
for fn,k,lab in F:
    base=fn.split('/')[-1]; a,v=base.rsplit('-v',1); nm=f'{a}-v{int(v)+1:02d}.md'
    open(M+nm,'w').write(ortho(travel(open(D+fn+'.md',encoding='utf-8').read()))); print(nm)
