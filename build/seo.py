# SEO / AI-readiness head tags for the generated pages (canonical, description, Open Graph, JSON-LD).
import re,html,json
B='https://thechurchofzacidriver.github.io/inequality-book/'
HOME='https://thechurchofzacidriver.github.io/'
BOOK='نابرابری، زمین، مسکن، مالیات'
LIC='https://creativecommons.org/licenses/by-nc/4.0/'
AUTH={"@type":"Person","name":"AcidRiver","url":"https://github.com/thechurchofzacidriver"}
MOD='2026-12-05'  # update with each release (dateModified)
CUSTOM={'app.html':'برگهٔ کاربردی برای مستأجر، بر پایهٔ کتاب: امروز چه می‌توانم بکنم؟'}
def _ld(o): return '<script type="application/ld+json" data-seo="1">'+json.dumps(o,ensure_ascii=False,separators=(',',':'))+'</script>'
def describe(f,title,content):
    if f in CUSTOM: return CUSTOM[f]
    body=content[content.find('</h1>'):]
    ps=[re.sub(r'<[^>]+>','',x).strip() for x in re.findall(r'<p[^>]*>(.*?)</p>',body,re.S)]
    ps=[x for x in ps if len(x)>60 and 'نشان ⚑' not in x]
    d=re.sub(r'\s+',' ',html.unescape(ps[0] if ps else title))
    return d[:157].rsplit(' ',1)[0]+'…' if len(d)>160 else d
def head_seo(f,title,content):
    url=B if f=='index.html' else B+f
    img=B+'assets/og.png'
    d=describe(f,title,content) if f!='index.html' else 'کتابی تطبیقی با آیینهٔ ایران؛ با ارجاع به منبع، ادعاهای ثبت‌شده و اختلاف منابع.'
    t=title if f=='index.html' else title+' · '+BOOK
    e=lambda x:html.escape(x,quote=True)
    m=(f'<meta name="description" content="{e(d)}"><link rel="canonical" href="{url}"><meta property="og:type" content="{"book" if f=="index.html" else "article"}">'
       f'<meta property="og:locale" content="fa_IR"><meta property="og:title" content="{e(t)}"><meta property="og:description" content="{e(d)}"><meta property="og:url" content="{url}">'
       f'<meta property="og:image" content="{img}"><meta name="twitter:card" content="summary_large_image">')
    if f=='index.html':
        ld=_ld({"@context":"https://schema.org","@type":"Book","name":BOOK,"url":url,"inLanguage":"fa","author":AUTH,"description":d,"license":LIC,"isAccessibleForFree":True,"dateModified":MOD,"image":img,"genre":"پژوهش تطبیقی"})
    else:
        ld=_ld({"@context":"https://schema.org","@type":"Chapter","name":title,"url":url,"inLanguage":"fa","author":AUTH,"description":d,"license":LIC,"isPartOf":{"@type":"Book","name":BOOK,"url":B},"dateModified":MOD})
        ld+=_ld({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":1,"name":"کتاب‌ها","item":HOME},{"@type":"ListItem","position":2,"name":BOOK,"item":B},{"@type":"ListItem","position":3,"name":title,"item":url}]})
    return m,ld
