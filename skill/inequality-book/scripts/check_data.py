#!/usr/bin/env python3
"""اعتبارسنج ساختار data/*.csv.   python3 -I scripts/check_data.py
بررسی: ستون‌ها، id یکتا، وضعیت‌های مجاز، ردیف verified بی‌؟، تضادها، ورودی‌های derived،
هر کشور geo.csv با status مناسب. کد خروج ۱ اگر خطا باشد."""
import csv, re, sys
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
def rows(n):
    with (D / n).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))
err = []
vocab = {r["status"] for r in rows("status-vocab.csv")}
def ok_status(s):
    return s in vocab or any(s.startswith(v[:-1]) for v in vocab if v.endswith("*")) or s.startswith("conflict") or s.split("→")[0] in ("hypothesis", "lead")
claims = rows("claims.csv")
need = ["id","chapter","claim","value","unit","year","geo","definition","tier","source","ref_detail","url","plain_fa","status","verified_on"]
if list(claims[0].keys()) != need: err.append(f"claims.csv ستون‌ها: {list(claims[0].keys())}")
ids = [c["id"] for c in claims]
if len(ids) != len(set(ids)): err.append("id تکراری در claims.csv")
cf = {r["id"] for r in rows("conflicts.csv")}
geo = {r["country"]: r for r in rows("geo.csv")}
errata = {r["corrected_claim"] for r in rows("errata.csv") if r["corrected_claim"]}
LEGAL = re.compile(r"ماده|اصل\s|قانون|مصوب|ضمانت اجرا|آیین‌نامه|بخشنامه")
warn = []
for c in claims:
    st = c["status"]
    if c["verified_on"] and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", c["verified_on"]): err.append(f"{c['id']}: verified_on باید YYYY-MM-DD باشد «{c['verified_on']}»")
    if st == "verified" and not c["verified_on"]: warn.append(f"{c['id']}: verified بی‌تاریخ تأیید (staleness.py stamp {c['id']})")
    if st == "verified" and c["tier"] == "tertiary": err.append(f"{c['id']}: verified با tier=tertiary")
    if st == "verified" and LEGAL.search(c["claim"] + " " + c["definition"]) and c["tier"] != "primary":
        err.append(f"{c['id']}: گزارهٔ حقوقی فقط با منبع primary verified می‌شود (tier={c['tier']})")
    if st in ("corrected", "rejected", "rejected-unit") and c["id"] not in errata: err.append(f"{c['id']}: {st} بی‌ردیف در errata.csv")
    if not ok_status(st): err.append(f"{c['id']}: وضعیت ناشناخته «{st}»")
    if st in ("verified",) and any(c[k] in ("", "?", "—") for k in ("value", "unit", "year", "source")):
        err.append(f"{c['id']}: verified با فیلد ناقص")
    m = re.match(r"conflict-(CF\d+)", st)
    if m and m.group(1) not in cf: err.append(f"{c['id']}: {m.group(1)} در conflicts.csv نیست")
    if st == "derived":
        for d in re.findall(r"C-\d+|geo:[A-Za-z\-]+", c["source"]):
            if d.startswith("geo:") and d[4:] not in geo: err.append(f"{c['id']}: {d} در geo.csv نیست")
            if d.startswith("C-") and d not in ids: err.append(f"{c['id']}: {d} در claims.csv نیست")
        if not re.search(r"C(?:N)?-\d+|geo:", c["source"]): err.append(f"{c['id']}: derived بدون ورودی")
for fn in ("indicators.csv", "iran.csv", "geo.csv"):
    for r in rows(fn):
        if not ok_status(r["status"]): err.append(f"{fn}: وضعیت ناشناخته «{r['status']}» ({list(r.values())[0]})")
        if r["status"] == "verified" and "?" in list(r.values())[1:4]: err.append(f"{fn}: verified با ؟ ({list(r.values())[0]})")
nv = {(r["axis"], r["value"]) for r in rows("norm-vocab.csv")}
for r in rows("iran.csv"):
    for ax in ("norm_status", "enforce_status"):
        v = r.get(ax, "—")
        if v != "—" and (ax, v) not in nv: err.append(f"iran.csv: {ax} نامعتبر «{v}» ({r['metric']})")
for w in warn: print("W", w)
print("\n".join(err) or "data OK"); sys.exit(1 if err else 0)
