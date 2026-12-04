#!/usr/bin/env python3
"""export_html.py — خروجی ساخته‌شدهٔ chapter_tool (فصل یا بریف) → یک صفحهٔ HTML خودکفا، راست‌به‌چپ، با پیوند [۱]↔منابع.
  python3 -I scripts/export_html.py built.md -o out.html [--title عنوان] [--pdf]
موتور: pandoc اگر باشد، وگرنه بستهٔ python «markdown». --pdf (اختیاری) فقط اگر weasyprint نصب باشد؛ وگرنه پیام روشن و HTML ساخته می‌شود.
بدون شبکه و بی‌فونت بیرونی (پشتهٔ فونت: Vazirmatn، Tahoma، sans-serif). ⚑ و برچسب‌ها همان‌اند که در built.md هستند."""
import re, sys, shutil, subprocess, html
from pathlib import Path
CSS = """:root{--bg:#fff;--fg:#1b1b1f;--mut:#5b5b66;--line:#d9d9e0;--acc:#7a3b00;--flag:#b00020}
@media (prefers-color-scheme:dark){:root{--bg:#16161a;--fg:#e8e8ee;--mut:#a0a0ad;--line:#33333c;--acc:#f0a867;--flag:#ff8a9a}}
html{box-sizing:border-box}*,*:before,*:after{box-sizing:inherit}
body{margin:0 auto;max-width:42rem;padding:2rem 1.2rem 4rem;background:var(--bg);color:var(--fg);font:1.05rem/2 Vazirmatn,Tahoma,"Noto Naskh Arabic",sans-serif}
h1,h2,h3{line-height:1.5;margin:2rem 0 .6rem}h1{font-size:1.7rem}h2{font-size:1.35rem;border-bottom:1px solid var(--line);padding-bottom:.3rem}
blockquote{margin:1rem 0;padding:.2rem 1rem;border-inline-start:3px solid var(--acc);color:var(--mut)}
a{color:var(--acc)}table{border-collapse:collapse;display:block;overflow-x:auto;max-width:100%}th,td{border:1px solid var(--line);padding:.4rem .6rem}
sup.ref a{text-decoration:none}.flag{color:var(--flag)}p.src{font-size:.92rem;color:var(--mut);margin:.4rem 0}
@media print{body{max-width:none;font-size:11pt}}"""
def to_html(md):
    if shutil.which("pandoc"):
        return subprocess.run(["pandoc", "-f", "markdown-smart", "-t", "html5"], input=md, capture_output=True, text=True, check=True).stdout
    try: import markdown
    except ImportError: sys.exit("نه pandoc نصب است نه بستهٔ markdown (pip install markdown)")
    return markdown.markdown(md, extensions=["tables"])
def link_refs(h):
    h = re.sub(r"<p>(\[([۰-۹]+)⚑?\])", lambda m: f'<p class="src" id="src-{m.group(2)}">{m.group(1)}', h)
    def body(m):
        return re.sub(r"\[([۰-۹]+)(⚑?)\]", lambda k: f'<sup class="ref"><a href="#src-{k.group(1)}">[{k.group(1)}]</a></sup>{"<span class=flag>⚑</span>" if k.group(2) else ""}', m.group(0))
    parts = re.split(r'(<p class="src"[^>]*>.*?</p>)', h, flags=re.S)
    return "".join(p if p.startswith('<p class="src"') else body(re.match(r".*", p, re.S)) for p in parts)
def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"): sys.exit(__doc__)
    src = Path(a[0]); out = Path(a[a.index("-o") + 1]) if "-o" in a else src.with_suffix(".html")
    md = re.sub(r"<!--.*?-->\n?", "", src.read_text(encoding="utf8"), flags=re.S)
    title = a[a.index("--title") + 1] if "--title" in a else (re.search(r"^#\s+(.+)$", md, re.M) or [0, src.stem])[1].strip()
    page = f'<!doctype html><html lang="fa" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{CSS}</style></head><body>{link_refs(to_html(md))}</body></html>'
    out.write_text(page, encoding="utf8"); print("wrote", out, f"({len(page)//1024} KB)")
    if "--pdf" in a:
        try: import weasyprint
        except ImportError: print("PDF ساخته نشد: weasyprint نصب نیست (pip install weasyprint)؛ HTML آماده است و با چاپ مرورگر PDF می‌شود."); return
        weasyprint.HTML(string=page).write_pdf(str(out.with_suffix(".pdf"))); print("wrote", out.with_suffix(".pdf"))
main()
