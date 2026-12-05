import re,html,markdown
D='../text/'  # folder of the current md files
F=[('preface-v02','pre','پیش‌گفتار'),('intro-v02','intro','مقدمه'),('ch01-v08','ch1','فصل ۱'),('ch02-v09','ch2','فصل ۲'),('ch03-v15','ch3','فصل ۳'),('ch04-v12','ch4','فصل ۴'),('ch05-v20','ch5','فصل ۵'),('ch06-v01','ch6','فصل ۶'),('ch07-v07','ch7','فصل ۷'),('conclusion-v07','end','جمع‌بندی'),('appendix-tenant-v04','app','پیوست')]
fa=str.maketrans('0123456789','۰۱۲۳۴۵۶۷۸۹')
def num(s): return int(s.translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹','0123456789')))
def link(t): return re.sub(r'https?://[^\s<؛]+',lambda m:f'<a href="{m[0]}" dir="ltr">{m[0]}</a>',t)
out=[];toc=[];rep=[]
for fn,k,lab in F:
    s=open(D+fn+'.md',encoding='utf-8').read().replace('<!--role:appendix-->','')
        assert s.count('[۱⚑] |')==1; s=s.replace('[۱⚑] |','[۱] |')
    body,_,src=s.partition('\n**منابع**')
    lines=body.strip().split('\n')
    title=lines.pop(0).lstrip('# ').strip()
    while lines and not lines[0].strip(): lines.pop(0)
    if lines and re.match(r'^\*[^*].*\*$',lines[0]): rep.append((fn,lines.pop(0)))
    body='\n'.join(lines).strip()
    body=re.sub(r'^---\s*\n','',body); body=re.sub(r'\n---\s*$','',body.strip())
    h=markdown.markdown(body,extensions=['tables'])
    defs={}; tail=[]
    cur=None
    for l in src.split('\n'):
        m=re.match(r'^\[([۰-۹]+)(⚑?)\]\s*(.*)',l)
        if m: cur=num(m[1]); assert cur not in defs; defs[cur]=[m[1],m[2],[m[3]]]
        elif cur and l.startswith('    '): defs[cur][2].append(l.strip())
        elif l.strip() and l.strip()!='---': cur=None; tail.append(l)
    seen=set()
    def ref(m):
        n=num(m[1]); assert n in defs,(fn,n)
        i='' if n in seen else f' id="{k}-r{n}"'; seen.add(n)
        return f'<sup{i} class="{"fl" if m[2] else "fn"}"><a href="#{k}-f{n}">{m[1]}{m[2]}</a></sup>'
    h=re.sub(r'\[([۰-۹]+)(⚑?)\]',ref,h)
    h=re.sub(r'<p>((?:(?!</p>).)*?⚑(?:(?!</p>).)*)</p>',r'<div class="flag"><b>⚑ نیازمند تأیید</b><p>\1</p></div>',h,flags=re.S)
    h=h.replace('<table>','<div class="tw"><table>').replace('</table>','</table></div>').replace('<hr />','')
    # Iran mirror: boxed section
    h=re.sub(r'<h2>(آیینه(?:ٔ|\u200c?ی) ایران.*?)</h2>(.*?)(?=<h2>|<h3>کادر|$)',r'<h2 class="ir">\1</h2><section class="iran">\2</section>',h,flags=re.S)
    if defs or tail:
        h+='<div class="src"><h4>منابع</h4>'
        for n,(d,fl,ls) in defs.items():
            back=f'<a href="#{k}-r{n}">↑</a>' if n in seen else ''
            h+=f'<div id="{k}-f{n}"><b>[{d}{fl}]</b> {back} '+'<br>'.join(link(html.escape(x,quote=False)) for x in ls)+'</div>'
        if tail: h+=markdown.markdown('\n\n'.join(tail))
        h+='</div>'
    t=title.replace(lab+': ','').replace(lab+'؛ ','')
    toc.append(f'<li><a href="#{k}"><small>{lab}</small>{t if t!=lab else ""}</a></li>')
    head=f'<div class="ch"><div>'+(f'<small>{lab}</small>' if t!=lab else '')+f'<h1>{t}</h1></div></div>'
    out.append(f'<article id="{k}">{head}<main>{h}</main></article>')
    print(fn,len(defs),'refs used',len(seen),'unused',sorted(set(defs)-seen),'flagboxes',h.count('class="flag"'),'fl',h.count('class="fl"'))
css=open('b2.py',encoding='utf-8').read().split("css='''")[1].split("'''")[0]
css=re.sub(r'\n\.[bc]\{[^\n]*','',css); css=re.sub(r'\n(nav|button)[^\n]*','',css).replace('.a{',':root{')
css+='''html{scroll-behavior:smooth}header h1{font-size:clamp(40px,9vw,80px)}
.bar{position:sticky;top:0;z-index:3;background:#006D77;color:#fff;padding:6px 18px}.bar summary{cursor:pointer;font-weight:700}.bar ol{list-style:none;margin:0;padding:6px 0;max-width:680px;max-height:70vh;overflow:auto}.bar a{color:#fff;text-decoration:none;display:block}.bar small{display:inline-block;min-width:96px;color:#fff}
.ch{background:var(--cov);color:#fff;padding:56px 20px 40px;border-bottom:12px solid #FF5A5F}.ch>div{max-width:680px;margin:auto}.ch h1{margin:0;font-size:clamp(32px,7vw,52px)}article{scroll-margin-top:48px}
a{color:#006D77}h3{margin:32px 0 8px;color:var(--hd)}h2.ir{background:var(--box);color:#fff;margin-bottom:0}.iran{border-inline:4px solid #006D77;border-bottom:4px solid #006D77;padding:4px 18px}.iran h3{font-size:21px}
.flag{margin:24px 0}sup a{color:inherit;text-decoration:none}sup.fn a{color:#006D77;font-weight:700}sup,[id*="-f"]{scroll-margin-top:60px}
.src{font-size:13px;line-height:1.9;border-top:6px solid #006D77;margin-top:48px;overflow-wrap:anywhere}.src h4{font-size:20px;margin:12px 0}.src>div{padding:8px 0;border-bottom:1px solid #cfe1e3}.src>div:target{background:#FF5A5F;color:#041F1F;padding-inline:8px}.src>div:target a{color:#041F1F}
footer{background:#006D77;color:#fff;padding:28px 20px;font-size:14px;text-align:center}
@media print{.bar{display:none}article{break-before:page}*{print-color-adjust:exact;-webkit-print-color-adjust:exact}.src>div{break-inside:avoid}}'''
cover='<header><small>کتاب تطبیقی با آیینهٔ ایران</small><h1>نابرابری، زمین، مسکن، مالیات</h1><p>چرا زحمت ما فقیرمان می‌کند؟</p></header>'
ver='، '.join(f.split('/')[-1] for f,_,_ in F)
page=f'<!DOCTYPE html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>نابرابری، زمین، مسکن، مالیات</title><link href="https://fonts.googleapis.com/css2?family=Vazirmatn:wght@400;700;800&display=swap" rel="stylesheet"><style>{css}</style></head><body><details class="bar"><summary>☰ فهرست</summary><ol>{"".join(toc)}</ol></details>{cover}{"".join(out)}<footer>پیش‌نویس · ساخت ۱۳ آذر ۱۴۰۵ (۴ دسامبر ۲۰۲۶)<br>نشان ⚑ یعنی مورد هنوز نیازمند تأیید است.<br><bdi dir="ltr">{ver}</bdi></footer><script>document.querySelectorAll(".bar a").forEach(a=>a.onclick=()=>document.querySelector(".bar").open=false)</script></body></html>'
open('inequality-book-v01.html','w',encoding='utf-8').write(page)
for r in rep: print(r)
