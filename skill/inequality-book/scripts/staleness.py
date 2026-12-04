#!/usr/bin/env python3
"""staleness.py — دروازهٔ کهنگی (data/meta.csv: staleness_gate_days، last_refresh) و تاریخ تأیید (claims.csv: verified_on).
  python3 -I scripts/staleness.py check [--final] [--claims PATH] [--today YYYY-MM-DD]
      گزارش: ردیف verified/verified-soft با verified_on کهنه یا بی‌تاریخ؛ last_refresh کهنه. با --final خروج ۱ اگر هر کدام باشد.
  python3 -I scripts/staleness.py stamp C-01 [YYYY-MM-DD]   تاریخ تأیید را می‌نویسد (فقط verified/verified-soft)
  python3 -I scripts/staleness.py mark-stale [--apply]       ردیف‌های کهنه را verified→stale می‌کند (بدون --apply فقط نمایش؛ مرحلهٔ ۱ مادهٔ 07)
  python3 -I scripts/staleness.py refreshed [YYYY-MM-DD]     last_refresh را ثبت می‌کند (پس از دور تازه‌سازی)"""
import csv, sys, datetime
from pathlib import Path
D = Path(__file__).resolve().parent.parent / "data"
def args(flag, default=None):
    return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else default
CP = Path(args("--claims", D / "claims.csv")); today = datetime.date.fromisoformat(args("--today", datetime.date.today().isoformat()))
def load(p):
    with Path(p).open(encoding="utf8", newline="") as f: r = csv.reader(f); h = next(r); return h, [dict(zip(h, x)) for x in r]
def save(p, h, rows):
    with Path(p).open("w", encoding="utf8", newline="") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(h); [w.writerow([r[k] for k in h]) for r in rows]
def meta():
    _, m = load(D / "meta.csv"); return {r["key"]: r["value"] for r in m}
def age(s): return (today - datetime.date.fromisoformat(s)).days
def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"; h, rows = load(CP); gate = int(meta().get("staleness_gate_days") or 90)
    live = [r for r in rows if r["status"] in ("verified", "verified-soft")]
    if cmd == "stamp":
        cid = sys.argv[2]; d = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else today.isoformat()
        datetime.date.fromisoformat(d); hit = [r for r in live if r["id"] == cid]
        if not hit: sys.exit(f"{cid}: یافت نشد یا status ∉ verified/verified-soft")
        hit[0]["verified_on"] = d; save(CP, h, rows); print("stamped", cid, d); return 0
    if cmd == "refreshed":
        d = sys.argv[2] if len(sys.argv) > 2 else today.isoformat(); datetime.date.fromisoformat(d)
        mh, m = load(D / "meta.csv")
        for r in m:
            if r["key"] == "last_refresh": r["value"] = d
        save(D / "meta.csv", mh, m); print("last_refresh =", d); return 0
    stale = [r for r in live if r["verified_on"] and age(r["verified_on"]) > gate]
    undated = [r for r in live if not r["verified_on"]]
    lr = meta().get("last_refresh", ""); lr_old = (not lr) or age(lr) > gate
    if cmd == "mark-stale":
        for r in stale: print(("stale ← " if "--apply" in sys.argv else "would stale: ") + r["id"], r["verified_on"])
        if "--apply" in sys.argv:
            for r in stale: r["status"] = "stale"
            save(CP, h, rows)
        return 0
    for r in stale: print(f"E stale-claim {r['id']}: verified_on={r['verified_on']} ({age(r['verified_on'])} روز > {gate})")
    for r in undated: print(f"W undated-claim {r['id']}: {r['status']} بی‌verified_on")
    print(f"{'E' if lr_old else 'ok'} last_refresh={lr or 'ثبت‌نشده'} (آستانه {gate} روز)")
    print(f"staleness: {len(live)} ردیف زنده · {len(stale)} کهنه · {len(undated)} بی‌تاریخ")
    return 1 if "--final" in sys.argv and (stale or undated or lr_old) else 0
sys.exit(main())
