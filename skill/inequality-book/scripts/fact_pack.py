#!/usr/bin/env python3
"""fact_pack.py — بستهٔ واقعیت فشرده برای پاسخ کوتاه (بی‌بارگذاری کل ماژول‌ها).
  python3 -I scripts/fact_pack.py [--geo SK] [--chapter زمین] [--max 40] [--all-status]
فقط ردیف‌های مجاز در نثر نهایی (verified, derived, confirmed-gap, illustrative) را می‌آورد؛ با --all-status بقیه با نشان ⚑ هم می‌آیند.
هر خط: id | ادعا | مقدار واحد | سال | جغرافیا | وضعیت | منبع. اگر چیزی نبود، صریح می‌گوید که «بسته خالی است».
نکته برای پاسخ: عددی خارج از این بسته را از حافظه نگو؛ بنویس «تأییدشده در دادهٔ کتاب نیست»."""
import csv, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
OK = {"verified", "derived", "confirmed-gap", "illustrative"}
def a(f, d=None): return sys.argv[sys.argv.index(f) + 1] if f in sys.argv else d
geo, ch, mx = a("--geo"), a("--chapter"), int(a("--max", 40)); allst = "--all-status" in sys.argv
import re
allrows = list(csv.DictReader((D / "claims.csv").open(encoding="utf8", newline="")))
byid = {r["id"]: r for r in allrows}
geo_st = {r["country"]: r["status"] for r in csv.DictReader((D / "geo.csv").open(encoding="utf8", newline=""))}
def inputs_ok(r):
    """derived فقط وقتی مجاز است که همهٔ ورودی‌هایش مجاز باشند (قاعدهٔ status-vocab)."""
    if r["status"] != "derived": return True
    ins = re.findall(r"C-\d+|geo:[A-Za-z\-]+", r["source"])
    return bool(ins) and all((byid[i]["status"] in OK if i.startswith("C-") and i in byid else geo_st.get(i[4:], "") in OK) for i in ins)
rows = [r for r in allrows
        if (allst or r["status"] in OK) and r["status"] not in ("rejected", "rejected-unit", "corrected")
        and (allst or inputs_ok(r)) and (not geo or geo in r["geo"].split("/")) and (not ch or ch in r["chapter"])]
print(f"# fact pack — {len(rows)} ردیف" + (f" · geo={geo}" if geo else "") + (f" · فصل={ch}" if ch else ""))
if not rows: print("بسته خالی است: هیچ ردیف مجازی برای این فیلتر نیست؛ عدد از حافظه نگو (دوباره جست‌وجو یا --all-status).")
for r in rows[:mx]:
    flag = "" if r["status"] in OK else " ⚑"
    print(f"{r['id']} | {r['claim']} | {r['value']} {r['unit']} | {r['year']} | {r['geo']} | {r['status']}{flag} | {r['source']}")
if len(rows) > mx: print(f"… {len(rows) - mx} ردیف دیگر (--max برای بیشتر)")
