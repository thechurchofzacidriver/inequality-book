#!/usr/bin/env python3
"""ابزار فصل: lint و build برای پیش‌نویس‌های کتاب «نابرابری».

استفاده:
  python3 -I scripts/chapter_tool.py lint  CHAPTER.md [--final] [--allow-soft] [--data DIR]
  python3 -I scripts/chapter_tool.py build CHAPTER.md [-o OUT.md] [--final] [--allow-soft]
                                           [--show-labels] [--data DIR]

قرارداد نشانه‌گذاری پیش‌نویس (همه نامرئی در خروجی):
  [[C-12]]            برچسب ادعا (id در data/claims.csv) درست بعد از جمله‌ای که عدد/ادعای مستند دارد
  <!--F--> <!--A--> <!--O--> <!--S-->   برچسب بند: واقعیت / تحلیل / نظر / صحنه
  <!--role:X-->       نقش بخش: scene question constraint journey customs mirror objection
                      return bridge box appendix
  <!--draft-only--> ... <!--/draft-only-->   متن فقط-پیش‌نویس (راهنما، یادداشت راستی‌آزمایی، پرسش به کاربر)
  <!--footnotes-->    محل درج پانویس‌ها (اگر نبود، در انتها)

lint کد خروج ۱ می‌دهد اگر خطای E باشد. در حالت --final: ⚑، ادعای غیرمجاز، نقش‌های
ناقص و نشت متای پیش‌نویس همه خطا هستند.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")
ROLES_BODY = ["question", "constraint", "journey", "customs", "mirror",
              "objection", "return", "bridge"]
ROLES_TAIL = ["box", "appendix"]
ALLOWED_FINAL = {"verified", "confirmed-gap", "illustrative"}
SOFT = {"verified-soft"}
FLAG_STATUSES_PREFIX = ("unverified", "needs-primary", "stale", "lead-only", "conflict")
NEVER = ("corrected", "rejected", "rejected-unit")

TAG_RE = re.compile(r"\[\[([A-Za-z0-9_\-]+)\]\]")
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
LABEL_RE = re.compile(r"<!--\s*([FAOS])\s*-->")
ROLE_RE = re.compile(r"<!--\s*role:([a-z\-]+)\s*-->")
DRAFT_ONLY_RE = re.compile(r"<!--\s*draft-only\s*-->.*?<!--\s*/draft-only\s*-->", re.S)
FOREIGN_RE = re.compile(r"[Ͱ-ϿЀ-ӿ֐-׿぀-ヿ一-鿿가-힯]+")
LATIN_RE = re.compile(r"[A-Za-z][A-Za-z\-']*")
STRONG_NUM = {"درصد", "میلیون", "میلیارد", "هزار", "نود", "هشتاد", "هفتاد", "شصت",
              "پنجاه", "چهل", "بیست", "برابر", "هفتصد", "ششصد", "هشتصد", "نهصد",
              "پانصد", "چهارصد", "سیصد", "دویست"}
META_LEAKS = ("پایلوت", "پیش‌نویس ۰", "نشان ⚑", "تأیید یا حذف", ".csv", "راستی‌آزمایی نشده",
              "نسخهٔ نهایی باید", "نسخهٔ نهایی راه ندارند")


def load_lines(path):
    if not path.exists():
        return []
    return [l.strip() for l in path.read_text(encoding="utf8").splitlines()
            if l.strip() and not l.startswith("#")]


def load_claims(data_dir):
    p = Path(data_dir) / "claims.csv"
    claims = {}
    if p.exists():
        with p.open(encoding="utf8", newline="") as f:
            for row in csv.DictReader(f):
                claims[row["id"]] = row
    g = Path(data_dir) / "geo.csv"
    if g.exists():  # ردیف‌های geo.csv به‌عنوان ورودی ادعاهای derived (geo:XX)
        with g.open(encoding="utf8", newline="") as f:
            for row in csv.DictReader(f):
                claims["geo:" + row["country"]] = {"id": "geo:" + row["country"], "status": row["status"],
                                                   "source": "", "claim": row["country"]}
    return claims


def claim_ok_final(cid, claims, allow_soft, seen=None):
    """آیا ادعا در نسخهٔ نهایی مجاز است؟ → (bool, دلیل)"""
    seen = seen or set()
    if cid in seen:
        return False, "دور در derived"
    seen.add(cid)
    c = claims.get(cid)
    if not c:
        return False, "id ناشناخته"
    st = c["status"].strip()
    if st in ALLOWED_FINAL:
        return True, st
    if st in SOFT:
        return (allow_soft, st if allow_soft else "verified-soft (نیازمند ارتقا یا --allow-soft)")
    if st == "derived":
        deps = re.findall(r"C-\d+|geo:[A-Za-z\-]+", c.get("source", ""))
        if not deps:
            return False, "derived بدون ورودی ثبت‌شده"
        for d in deps:
            ok, why = claim_ok_final(d, claims, allow_soft, seen)
            if not ok:
                return False, f"derived ← {d}: {why}"
        return True, "derived"
    if st.startswith("conflict"):
        return (allow_soft, st if allow_soft else f"{st} (هر دو سو و منبع‌شان باید در نثر بیاید)")
    return False, st


def fa_digits(text):
    """رقم‌های ساده را فارسی می‌کند، جز در شناسه‌های لاتین (ilc_di12، C-46) و نشانی‌ها."""
    def one(m):
        return m.group().translate(PERSIAN_DIGITS)
    parts = re.split(r"(https?://\S+)", text)
    return "".join(p if p.startswith("http") else re.sub(r"(?<![A-Za-z_\-0-9])[0-9]+(?![A-Za-z_])", one, p) for p in parts)


def needs_flag(status):
    st = status.strip()
    return st.startswith(FLAG_STATUSES_PREFIX)


def split_regions(text):
    """متن را به ناحیهٔ بدنه و دنباله (کادر/پیوست) تقسیم می‌کند."""
    lines = text.split("\n")
    cut = len(lines)
    for i, l in enumerate(lines):
        if re.match(r"^#{2,3}\s*(کادر|پیوست)", l) or re.search(r"<!--\s*role:(box|appendix)\s*-->", l):
            cut = i
            break
    return lines[:cut], lines[cut:]


def paragraphs(lines, start_line=1):
    """بندها را با شمارهٔ خط برمی‌گرداند؛ تیتر، نقل‌قول، جدول و خط افقی نادیده."""
    out, buf, first = [], [], None
    def flush():
        nonlocal buf, first
        if buf:
            out.append((first, "\n".join(buf)))
        buf, first = [], None
    for i, l in enumerate(lines, start_line):
        s = l.strip()
        if not s:
            flush()
            continue
        if s.startswith(("#", ">", "|", "---")) or re.fullmatch(r"(<!--.*?-->\s*)+", s):
            flush()
            continue
        if first is None:
            first = i
        buf.append(l)
    flush()
    return out


def clean_prose(p):
    p = COMMENT_RE.sub(" ", p)
    p = TAG_RE.sub(" ", p)
    p = re.sub(r"`[^`]*`", " ", p)
    p = re.sub(r"https?://\S+", " ", p)
    return p


def words(p):
    return re.findall(r"[؀-ۿA-Za-z0-9‌]+", p)


def blank_draft_only(text):
    """متن فقط-پیش‌نویس را خالی می‌کند ولی شمارهٔ خط‌ها را نگه می‌دارد."""
    return DRAFT_ONLY_RE.sub(lambda m: re.sub(r"[^\n]", "", m.group()), text)


def lint(text, claims, final=False, allow_soft=False, assets=ROOT / "assets"):
    issues = []
    def add(level, code, line, msg):
        issues.append((level, code, line, msg))

    src = blank_draft_only(text)
    allow_latin = {w.lower() for w in load_lines(assets / "latin-allowlist.txt")}
    banned = load_lines(assets / "banned-phrases.txt")

    # ۱) حروف بیگانه و نویسه‌های عربی
    for i, l in enumerate(src.split("\n"), 1):
        l2 = COMMENT_RE.sub("", l)
        for m in FOREIGN_RE.finditer(l2):
            add("E", "foreign-script", i, f"حروف غیرفارسی/غیرلاتین «{m.group()}»")
        if re.search(r"[يك]", l2):
            add("E", "arabic-letters", i, "ي/ك عربی؛ باید ی/ک فارسی باشد")
        if re.search(r"[٠-٩]", l2):
            add("E", "arabic-digits", i, "ارقام عربی؛ باید ۰–۹ فارسی باشد")
        if "⚑" in l2 and final:
            add("E", "flag-in-final", i, "⚑ در نسخهٔ نهایی ممنوع است")

    body_lines, tail_lines = split_regions(src)
    tail_start = len(body_lines) + 1

    # A7: ریال و تومان در یک فصل
    body_txt = "\n".join(body_lines)
    if "ریال" in body_txt and "تومان" in body_txt:
        add("E", "rial-toman-mixed", 0, "ریال و تومان در یک فصل؛ یک واحد انتخاب کن و معادل را صریح بنویس")

    # ۲) فهرست/جدول در بدنه
    for i, l in enumerate(body_lines, 1):
        if re.match(r"^\s*([-*•–]|\d+[.)]|[۰-۹]+[.)])\s+\S", l):
            add("E", "list-in-body", i, "فهرست‌نویسی در بدنه ممنوع است")
        if l.strip().startswith("|"):
            add("E", "table-in-body", i, "جدول فقط در کادر/پیوست")

    # ۳) لاتین و نیم‌فاصله و ارقام در بدنه
    for ln, p in paragraphs(body_lines):
        t = clean_prose(p)
        for m in LATIN_RE.finditer(t):
            if m.group().lower() not in allow_latin:
                add("E", "latin-in-prose", ln, f"واژهٔ لاتین «{m.group()}» در نثر")
        if re.search(r"(?<![؀-ۿ])ن?می (?=[؀-ۿ])", t):
            add("W", "zwnj-mi", ln, "«می/نمی» بدون نیم‌فاصله")
        if re.search(r"[؀-ۿ] (ها|های|ام|ات|اش|مان|تان|شان|تر|ترین)(?![؀-ۿ])", t):
            add("W", "zwnj-suffix", ln, "پسوند جدا از واژه (نیم‌فاصله؟)")
        if re.search(r"(?:هفتاد|هشتاد|نود|شصت|پنجاه|چهل|سی|بیست)(?:‌| و )?(?:و )?(?:یک|دو|سه|چهار|پنج|شش|هفت|هشت|نه)?(?:‌| و )(?:[آ-ی‌]+ ){0,2}(?:دهم|صدم)", t):
            add("W", "spelled-number", ln, "عدد مرکب حرفی ناخوانا؛ با رقم فارسی بنویس")
        n = len(re.findall(r"آن‌ها|آنها", t))
        if n >= 3:
            add("W", "ambiguous-they", ln, f"«آن‌ها» {n} بار در یک بند؛ فاعل را نام ببر")
        for b in banned:
            if b in t:
                add("W", "banned-phrase", ln, f"عبارت اداری/کلیشه‌ای «{b}»")

    # ۴) برچسب‌های ادعا
    used = []
    for m in TAG_RE.finditer(src):
        cid = m.group(1)
        ln = src[:m.start()].count("\n") + 1
        used.append(cid)
        c = claims.get(cid)
        if not c:
            add("E", "unknown-claim", ln, f"id «{cid}» در claims.csv نیست")
            continue
        st = c["status"].strip()
        if st in NEVER:
            add("E", "banned-claim", ln, f"{cid} وضعیت {st} دارد و نباید در نثر بیاید")
        if final:
            ok, why = claim_ok_final(cid, claims, allow_soft)
            if not ok:
                add("E", "claim-not-final", ln, f"{cid}: {why}")

    # ۵) عدد بی‌برچسب
    for ln, p in paragraphs(body_lines):
        lab = LABEL_RE.search(p)
        if lab and lab.group(1) == "S":
            continue
        t = clean_prose(p)
        toks = re.findall(r"[؀-ۿ‌]+", t)
        hits = []
        for k, w in enumerate(toks):
            w0 = w.strip("‌")
            if w0 in STRONG_NUM and not (w0 == "برابر" and k > 0 and toks[k - 1] == "در"):
                hits.append(w0)
        if (hits or re.search(r"[0-9۰-۹]", t)) and not TAG_RE.search(p):
            add("E" if final else "W", "number-without-claim", ln,
                f"بند عدد دارد ({'، '.join(sorted(set(hits)))[:40]}) ولی [[id]] ندارد")

    # ۶) برچسب بند و نقش‌ها
    n_lab = {"F": 0, "A": 0, "O": 0, "S": 0}
    for ln, p in paragraphs(body_lines):
        m = LABEL_RE.search(p)
        if not m:
            add("W", "no-label", ln, "بند بی‌برچسب (F/A/O/S)")
            continue
        n_lab[m.group(1)] += 1
        if m.group(1) == "O" and TAG_RE.search(p):
            add("W", "opinion-with-claim", ln, "بند «نظر» نباید عدد مستند داشته باشد؛ بشکن")
    roles = [(m.group(1), src[:m.start()].count("\n") + 1) for m in ROLE_RE.finditer(src)]
    names = [r for r, _ in roles]
    for r in ROLES_BODY + ROLES_TAIL:
        if r not in names:
            add("E" if final else "W", "missing-role", 0, f"نقش «{r}» در فصل نیست")
    order = [r for r in names if r in ROLES_BODY]
    exp = [r for r in ROLES_BODY if r in order]
    if order != exp:
        add("W", "role-order", 0, f"ترتیب نقش‌ها: {order} ← انتظار {exp}")
    if "box" in names and "appendix" in names and names.index("box") > names.index("appendix"):
        add("W", "role-order", 0, "کادر باید پیش از پیوست بیاید")

    # ۷) آهنگ نثر
    sent_lens = []
    para_lens = []
    for ln, p in paragraphs(body_lines):
        t = clean_prose(p)
        t = re.sub(r"\*\*|\*", "", t)
        wc = len(words(t))
        para_lens.append(wc)
        if wc > 320:
            add("W", "long-paragraph", ln, f"بند {wc} واژه؛ اگر یک فکر نیست بشکن (سقف نرم ۳۲۰)")
        for s in re.split(r"[.!؟]\s", t):
            sw = len(words(s))
            if sw:
                sent_lens.append(sw)
            if sw > 50:
                add("W", "long-sentence", ln, f"جمله {sw} واژه؛ بشکن (سقف ۵۰)")
    avg = sum(sent_lens) / len(sent_lens) if sent_lens else 0
    if avg > 32:
        add("W", "avg-sentence", 0, f"میانگین طول جمله {avg:.1f} واژه؛ خواناییِ عمومی را بسنج")
    # نشانهٔ سبک تلگرافی/چک‌لیستی (نگرانی نویسنده): جمله‌ها و بندهای بیش‌ازحد کوتاه
    if sent_lens and len(sent_lens) >= 15 and avg < 11:
        add("W", "telegraphic", 0, f"میانگین جمله {avg:.1f} واژه؛ سبک تلگرافی؟ توضیح، پیوند علّی و مثال بیفزا")
    if para_lens and len(para_lens) >= 6:
        short = sum(1 for x in para_lens if x < 45) / len(para_lens)
        if short > 0.4:
            add("W", "thin-paragraphs", 0, f"{short:.0%} بندها کمتر از ۴۵ واژه‌اند؛ روایت کم‌جان یا چک‌لیستی؟")

    # ۸) صحنه (از ۴٫۷ کنار گذاشته شده)
    if re.search(r"<!--\s*role:scene", src):
        add("W", "scene-used", 0, "صحنهٔ ساختگی کنار گذاشته شده است (۴٫۷)")
    scene_words, in_scene = 0, False
    for i, l in enumerate(body_lines, 1):
        if re.search(r"role:scene", l):
            in_scene = True
            continue
        if in_scene and (l.startswith("#") or re.search(r"role:(question|constraint)", l)):
            break
        if in_scene and l.strip() and not l.strip().startswith(("---", "<!--")):
            scene_words += len(words(clean_prose(l)))
    if in_scene and scene_words < 60:
        add("W", "scene-thin", 0, f"صحنه {scene_words} واژه؛ برای صحنه کم‌جان است (سقف بالا نداریم)")

    # ۹) نشت متای پیش‌نویس
    if final:
        for i, l in enumerate(src.split("\n"), 1):
            for tok in META_LEAKS:
                if tok in l and not l.strip().startswith("<!--"):
                    add("E", "draft-leak", i, f"متای پیش‌نویس در نسخهٔ نهایی: «{tok}»")

    key_sent = len(re.findall(r"\*\*[^*\n]{25,}\*\*", "\n".join(body_lines)))
    if key_sent > 4:
        add("W", "too-many-key-sentences", 0, f"{key_sent} جملهٔ کلیدی پررنگ؛ سقف ۴")

    stats = {
        "claims_used": len(set(used)),
        "labels": n_lab,
        "avg_sentence": round(avg, 1),
        "scene_words": scene_words,
        "roles": names,
    }
    return issues, stats


def build(text, claims, final=False, allow_soft=False, show_labels=False):
    src = DRAFT_ONLY_RE.sub("", text) if final else text
    order, flagged = [], {}

    def repl(m):
        cid = m.group(1)
        if cid not in order:
            order.append(cid)
        k = order.index(cid) + 1
        c = claims.get(cid)
        fl = bool(c) and needs_flag(c["status"]) and not final
        flagged[cid] = fl
        return f"[{str(k).translate(PERSIAN_DIGITS)}{'⚑' if fl else ''}]"

    labels = {"F": "[واقعیت] ", "A": "[تحلیل] ", "O": "[نظر] "}
    def label_pass(par):
        m = LABEL_RE.search(par)
        if show_labels and m and m.group(1) in labels:
            return labels[m.group(1)] + par
        return par

    # برچسب‌ها را پیش از حذف کامنت‌ها روی بندها اعمال کن
    chunks = re.split(r"\n\s*\n", src)
    chunks = [label_pass(c) for c in chunks]
    src2 = "\n\n".join(chunks)
    src2 = TAG_RE.sub(repl, src2)
    src2 = re.sub(r"<!--\s*footnotes\s*-->", "@@FOOTNOTES@@", src2)
    src2 = COMMENT_RE.sub("", src2)
    src2 = re.sub(r"[ \t]+\n", "\n", src2)
    src2 = re.sub(r"\n{3,}", "\n\n", src2).strip() + "\n"

    notes = []
    for k, cid in enumerate(order, 1):
        c = claims.get(cid, {})
        num = str(k).translate(PERSIAN_DIGITS)
        plain = (c.get("plain_fa") or c.get("claim") or cid).strip()
        ref_bits = [x for x in (c.get("source", "").strip(), c.get("ref_detail", "").strip(),
                                c.get("year", "").strip()) if x and x not in ("—", "?")]
        ref = "؛ ".join(ref_bits) or "منبع ثبت نشده"
        if c.get("url"):
            ref += "  " + c["url"].strip()
        line = f"[{num}] {fa_digits(plain)}\n    ارجاع: {fa_digits(ref)}"
        if not final:
            line += f"\n    ‹{cid} · {c.get('tier', '?')} · {c.get('status', '?')}›"
        notes.append(line)
    if notes:
        block = "**منابع**\n\n" + "\n\n".join(notes) + "\n"
        if "@@FOOTNOTES@@" in src2:
            src2 = src2.replace("@@FOOTNOTES@@", block)
        else:
            src2 = src2.rstrip("\n") + "\n\n---\n\n" + block
    else:
        src2 = src2.replace("@@FOOTNOTES@@", "")
    return src2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["lint", "build"])
    ap.add_argument("file")
    ap.add_argument("--final", action="store_true")
    ap.add_argument("--allow-soft", action="store_true")
    ap.add_argument("--show-labels", action="store_true")
    ap.add_argument("--brief", action="store_true", help="بریف سیاست‌گذار: لینت فصل اجرا نشود؛ از lint_brief.py استفاده کن")
    ap.add_argument("--data", default=str(ROOT / "data"))
    ap.add_argument("-o", "--out")
    a = ap.parse_args()

    text = Path(a.file).read_text(encoding="utf8")
    claims = load_claims(a.data)

    if a.cmd == "build":
        issues = [] if a.brief else lint(text, claims, a.final, a.allow_soft)[0]
        errs = [i for i in issues if i[0] == "E"]
        if a.final and errs:
            for lv, code, ln, msg in errs:
                print(f"E {code} @{ln}: {msg}", file=sys.stderr)
            sys.exit("build --final متوقف شد؛ خطاها را رفع کن.")
        out = build(text, claims, a.final, a.allow_soft, a.show_labels)
        if a.out:
            Path(a.out).write_text(out, encoding="utf8")
            print(a.out)
            ids = sorted(set(TAG_RE.findall(DRAFT_ONLY_RE.sub("", text) if a.final else text)))
            led = ["# دفتر ادعاها", "", "| id | ادعا | مقدار | سال | منبع | tier | وضعیت |", "|---|---|---|---|---|---|---|"]
            for i in ids:
                c = claims.get(i, {})
                led.append("| " + " | ".join(str(c.get(k, "")).replace("|", "/") for k in
                           ("id", "claim", "value", "year", "source", "tier", "status")) + " |")
            Path(a.out).with_suffix(".ledger.md").write_text("\n".join(led) + "\n", encoding="utf8")
        else:
            sys.stdout.write(out)
        return

    issues, stats = lint(text, claims, a.final, a.allow_soft)
    for lv, code, ln, msg in sorted(issues, key=lambda x: (x[0] != "E", x[2])):
        print(f"{lv} {code:22s} @{ln:<4d} {msg}")
    e = sum(1 for i in issues if i[0] == "E")
    w = sum(1 for i in issues if i[0] == "W")
    print(f"\nخلاصه: {e} خطا، {w} هشدار | {stats}")
    print("نتیجه:", "FAIL" if e else "PASS", "(--final)" if a.final else "(draft)")
    sys.exit(1 if e else 0)


if __name__ == "__main__":
    main()
