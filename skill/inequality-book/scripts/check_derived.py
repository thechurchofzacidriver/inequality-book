#!/usr/bin/env python3
"""بازمحاسبهٔ اعداد مشتق؛ هیچ نسبتی در نثر از حافظه نیست.
استفاده:
  python3 -I scripts/check_derived.py density           # geo.csv: تراکم اعلام‌شده در برابر جمعیت÷مساحت
  python3 -I scripts/check_derived.py ratio NL IR       # نسبت تراکم دو کشور + پیشنهاد عبارت برای نثر
خروجی غیرصفر اگر اختلاف > ۸٪ باشد (نمونه: هلند ~۵۲۰ در برابر ۴۳۴ با مساحت کل).
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOL = 0.08


def num(x):
    try:
        return float(str(x).replace("~", "").replace(",", "").strip())
    except ValueError:
        return None


def rows():
    with (ROOT / "data" / "geo.csv").open(encoding="utf8", newline="") as f:
        return {r["country"]: r for r in csv.DictReader(f)}


def density(r):
    a, p = num(r["area_kkm2"]), num(r["pop_m"])
    return None if not a or p is None else p / a * 1000


W = ["", "یک", "دو", "سه", "چهار", "پنج", "شش", "هفت", "هشت", "نه", "ده", "یازده", "دوازده",
     "سیزده", "چهارده", "پانزده", "شانزده", "هفده", "هجده", "نوزده", "بیست"]


def word(n):
    return W[n] if 0 < n < len(W) else str(n)


def phrase(x):
    """عبارت پیشنهادی برای نثر (حرفی)."""
    if x >= 20:
        return f"حدود {round(x)} برابر"
    base, frac = int(x), x - int(x)
    if frac < 0.15:
        return f"حدود {word(base)} برابر"
    if frac < 0.4:
        return f"بیش از {word(base)} برابر"
    if frac < 0.6:
        return f"حدود {word(base)} و نیم برابر"
    return f"نزدیک {word(base + 1)} برابر"


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ("density", "ratio"):
        sys.exit(__doc__)
    g = rows()
    bad = 0
    if sys.argv[1] == "density":
        for c, r in g.items():
            d, s = density(r), num(r["density_stated"])
            if d is None or s is None:
                print(f"{c:7s} — داده ناقص (area={r['area_kkm2']}, pop={r['pop_m']})")
                continue
            diff = abs(s - d) / d
            flag = "ناسازگار" if diff > TOL else "ok"
            bad += diff > TOL
            print(f"{c:7s} محاسبه‌شده {d:8.0f} | اعلام‌شده {s:8.0f} | اختلاف {diff:5.1%} | مبنا={r['area_basis']} | {flag}")
    else:
        a, b = sys.argv[2], sys.argv[3]
        da, db = density(g[a]), density(g[b])
        if g[a]["area_basis"] != g[b]["area_basis"]:
            print("هشدار: مبنای مساحت دو کشور یکی نیست!")
            bad += 1
        print(f"{a}/{b} = {da / db:.2f} → «{phrase(da / db)}» (مبنا: {g[a]['area_basis']})")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
