#!/usr/bin/env python3
"""lint_brief.py — لینت بریف سیاست‌گذار، لایه‌آگاه.
python3 -I scripts/lint_brief.py brief.md [--final] [--data DIR]
نشانگر لایه: <!--layer:L1|L2|L3-->. خروجی 1 اگر E باشد."""
import re, sys, csv, argparse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import chapter_tool as ct

ROOT = Path(__file__).resolve().parent.parent
LIM = {"L1": (30, 6), "L2": (40, 8)}
NORM = ["لازم‌الاجرا", "تصویب‌شده در انتظار اجرا", "پیشنهادی", "معلق", "نامعلوم"]
CONF = ["تأییدشده", "مشروط", "نیازمند تأیید"]
ENF = ["فعال", "نیمه‌فعال", "معلق", "نامعلوم"]
OPT = ["اهرم", "مسئول", "هزینه", "امکان‌سنجی", "بازه", "نشانگر"]
PM = "فروردین اردیبهشت خرداد تیر مرداد شهریور مهر آبان آذر دی بهمن اسفند".split()
LAYER_RE = re.compile(r"<!--\s*layer:(L[123])\s*-->")

def banned():
    p = ROOT / "assets" / "banned-phrases.txt"
    return [l.strip() for l in p.read_text(encoding="utf8").splitlines() if l.strip() and not l.startswith("#")]

def clean(p):
    return re.sub(r"\[[۰-۹]+⚑?\]|\[\[C-[^\]]+\]\]|\*\*|`|<[^>]+>", "", p)

def sents(p):
    return [s for s in re.split(r"(?<=[.؟!؛])\s+", clean(p)) if len(s.split()) > 1]

def lint(text, claims, final=False):
    out = []
    add = lambda lv, code, ln, msg: out.append((lv, code, ln, msg))
    layer = None
    para, pstart = [], 0
    paras = []
    for i, l in enumerate(text.splitlines(), 1):
        m = LAYER_RE.search(l)
        if m:
            if para:
                paras.append((layer, pstart, " ".join(para)))
                para = []
            layer = m.group(1)
        if not l.strip() or l.startswith(("#", ">", "|", "<!--")):
            if para:
                paras.append((layer, pstart, " ".join(para)))
                para = []
            continue
        if not para:
            pstart = i
        para.append(l.strip().lstrip("-• ").strip())
    if para:
        paras.append((layer, pstart, " ".join(para)))

    if not LAYER_RE.search(text):
        add("E", "no-layer", 0, "نشانگر <!--layer:Lx--> یافت نشد")
    if not re.search(r"مشاوره[\u200c\u0654ٔ‌]*\s*حقوقی[^.\n]*نیست", text):
        add("E", "no-disclaimer", 0, "سلب مسئولیت نیست: «این بریف تحلیل سیاستی است و مشاورهٔ حقوقی برای پروندهٔ مشخص نیست»")
    for lay in ("L1", "L2", "L3"):
        if f"layer:{lay}" not in text:
            add("W", "layer-missing", 0, f"لایه {lay} نیست")
    # حروف ممنوع
    for m in re.finditer(r"[كي٠-٩]", text):
        add("E", "arabic-char", text[:m.start()].count("\n") + 1, "حرف/رقم عربی")
    body = ct.DRAFT_ONLY_RE.sub("", text)
    if "ریال" in body and "تومان" in body:
        add("E", "rial-toman-mixed", 0, "ریال و تومان در یک بریف")
    for m in re.finditer(r"(%s)\s+(\d{4}|[۰-۹]{4})(?!\s*(شمسی|هجری))" % "|".join(PM), body):
        pass  # تاریخ شمسی بدون ابهام است؛ فقط میلادی بی‌تقویم هشدار می‌گیرد
    if re.search(r"(ژانویه|فوریه|مارس|آوریل|مه|ژوئن|ژوئیه|اوت|سپتامبر|اکتبر|نوامبر|دسامبر)\s+[۰-۹0-9]{4}", body):
        add("W", "date-calendar", 0, "تاریخ میلادی را با «میلادی» مشخص کن")
    bl = banned()
    for lay, ln, p in paras:
        if lay is None:
            continue
        q = clean(p)
        # رقم لاتین در متن (رقم فارسی لازم)
        if re.search(r"(?<![A-Za-z\-0-9])[0-9]+(?![A-Za-z0-9])", re.sub(r"https?://\S+", "", q)):
            add("W", "latin-digit", ln, "رقم لاتین در بدنه؛ رقم فارسی بنویس: " + q[:40])
        for b in bl:
            if b in p:
                add("E", "banned-phrase", ln, b)
        if "به‌نظر می‌رسد" in p and "استنباط" not in p and "نیازمند تأیید" not in p:
            add("E", "hedge-unlabelled", ln, "«به‌نظر می‌رسد» بی‌برچسب")
        tags = ct.TAG_RE.findall(p)
        if "استنباط ما" in p and tags:
            add("W", "inference-with-citation", ln, "استنباط و ارجاع منبع در یک بند؛ جدا کن")
        if lay in LIM:
            ms, mp = LIM[lay]
            ss = sents(p)
            if len(ss) > mp:
                add("W", "para-long", ln, f"{len(ss)} جمله > {mp}")
            for s in ss:
                if len(s.split()) > ms:
                    add("W", "sentence-long", ln, f"{len(s.split())} واژه > {ms}: {s[:35]}")
        if lay == "L1":
            if re.search(r"فصل\s*[۰-۹0-9]+|رجوع به|ر\.ک", p):
                add("E", "l1-crossref", ln, "ارجاع به فصل/بخش دیگر در L1")
            if re.search(r"[۰-۹]{2,}|درصد|میلیارد|دلار", q) and not tags and not re.search(r"\[[۰-۹]+", p):
                add("E", "l1-unsourced-number", ln, "عدد بی‌منبع در L1: " + q[:40])
        for cid in tags:
            c = claims.get(cid)
            if c is None:
                add("E", "unknown-claim", ln, cid)
                continue
            if lay == "L1" and not ct.claim_ok_final(cid, claims, False)[0]:
                add("E", "l1-weak-claim", ln, f"{cid} ({c['status']}) در L1 مجاز نیست")
            elif final and not ct.claim_ok_final(cid, claims, False)[0]:
                add("E", "final-weak-claim", ln, f"{cid} ({c['status']})")
    # یافته‌های L1: ساختار و تعداد
    l1 = re.search(r"layer:L1(.*?)(?=<!--\s*layer:L2|\Z)", text, re.S)
    if l1:
        n = len(re.findall(r"\*\*یافتهٔ\s*[۰-۹0-9]+", l1.group(1)))
        if not 5 <= n <= 10:
            add("W", "l1-count", 0, f"{n} یافته؛ بازهٔ پیشنهادی ۵ تا ۷ (حداکثر ۱۰)")
        for blk in re.split(r"\*\*یافتهٔ", l1.group(1))[1:]:
            for k in ("چه شد", "چرا مهم است", "وضعیت"):
                if k not in blk:
                    add("E", "l1-form", 0, f"یافته بی‌«{k}»: {blk[:25].strip()}")
            m = re.search(r"وضعیت:\s*([^·\n]+)·\s*([^\n]+)", blk)
            if m:
                if m.group(1).strip() not in NORM:
                    add("E", "l1-norm-label", 0, f"برچسب هنجاری نامعتبر: {m.group(1).strip()}")
                if not any(m.group(2).strip().startswith(c) for c in CONF):
                    add("E", "l1-conf-label", 0, f"برچسب اطمینان نامعتبر: {m.group(2).strip()}")
            elif "وضعیت" in blk:
                add("E", "l1-status-form", 0, "وضعیت باید «هنجاری · اطمینان» باشد")
    # L2: گزینه‌ها شش‌مؤلفه‌ای؛ سه سناریو؛ واچ‌لیست
    l2 = re.search(r"layer:L2(.*?)(?=<!--\s*layer:L3|\Z)", text, re.S)
    if l2:
        t2 = l2.group(1)
        for blk in re.split(r"\*\*گزینه\s", t2)[1:]:
            blk = re.split(r"\n###|\n\*\*(?:پایه|مطلوب|نامطلوب)", blk)[0]
            miss = [k for k in OPT if not re.search(k, blk)]
            if miss:
                add("W", "option-incomplete", 0, f"گزینهٔ ناقص 🟡 ({blk[:12].strip()}): نبود {'، '.join(miss)}")
        for s in ("پایه", "مطلوب", "نامطلوب"):
            if not re.search(rf"\*\*{s}:", t2):
                add("W", "scenario-missing", 0, f"سناریوی {s} نیست")
        if "واچ‌لیست" not in t2:
            add("W", "watchlist-missing", 0, "واچ‌لیست تاریخ‌دار نیست")
    # L3: جدول دو محور
    l3 = re.search(r"layer:L3(.*)", text, re.S)
    if l3:
        for ln_, row in enumerate(l3.group(1).splitlines()):
            if row.startswith("|") and not re.match(r"\|\s*(قاعده|-)", row):
                cells = [c.strip() for c in row.strip("|").split("|")]
                if len(cells) >= 4 and any(cells):
                    if cells[2] not in NORM:
                        add("E", "l3-norm", 0, f"وضعیت هنجاری نامعتبر: {cells[2] or '(خالی)'}")
                    if cells[3] not in ENF:
                        add("E", "l3-enforce", 0, f"وضعیت اجرا نامعتبر: {cells[3] or '(خالی)'}")
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--data", default=str(ROOT / "data"))
    a = ap.parse_args()
    text = Path(a.file).read_text(encoding="utf8")
    iss = lint(text, ct.load_claims(a.data), a.final)
    for lv, code, ln, msg in iss:
        print(f"{lv} {code} @{ln}: {msg}")
    e = sum(1 for i in iss if i[0] == "E")
    print(f"E={e} W={len(iss) - e}")
    sys.exit(1 if e else 0)

if __name__ == "__main__":
    main()
