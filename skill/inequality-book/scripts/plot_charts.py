#!/usr/bin/env python3
"""نمودار فقط از data/*.csv؛ هیچ عددی از حافظهٔ مدل.

استفاده:
  python3 -I scripts/plot_charts.py [metric] [--all-status] [--fa]
      نمودار میله‌ای یک سنجه از indicators.csv (پیش‌فرض income_gini_after_tax).
      فقط verified/verified-soft؛ با --all-status همه، با هاشور برای ردیف‌های تأییدنشده.
  python3 -I scripts/plot_charts.py --density [--fa]
      تراکم خام کشورها (جمعیت÷مساحت کل، مقیاس لگاریتمی) از geo.csv.

--fa: برچسب فارسی. matplotlib ≥ 3.11 خودش RTL را درست می‌کشد؛ در نسخهٔ قدیمی‌تر
      arabic-reshaper و python-bidi لازم است (با --reshape / --no-reshape می‌شود دستی انتخاب کرد).
خروجی: assets/figures/<name>.png و <name>.caption.txt (شرح + منبع + tier + تاریخ برای پانویس شکل)

قواعد: واحدِ آمیخته خطاست؛ سال آمیخته در شرح می‌آید؛ هر شکل شرح منبع دارد.
"""
import sys
from datetime import date
from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parent.parent
FA = "--fa" in sys.argv
ALL = "--all-status" in sys.argv
args = [a for a in sys.argv[1:] if not a.startswith("--")]
GOOD = {"verified", "verified-soft", "derived", "confirmed-gap"}

FA_LABELS = {
    "income_gini_after_tax": "جینی درآمد پس از مالیات و انتقال",
    "wealth_gini": "جینی ثروت (برآورد UBS)",
    "median_wealth": "ثروت میانهٔ هر بزرگسال",
    "homeownership": "نرخ مالکیت مسکن",
    "density": "تراکم خام جمعیت (نفر در کیلومترمربع، مساحت کل، مقیاس لگاریتمی)",
}
FA_COUNTRY = {"IR": "ایران", "SG": "سنگاپور", "EG": "مصر", "JP": "ژاپن", "NL": "هلند", "KR": "کرهٔ جنوبی",
              "UK": "بریتانیا", "TR": "ترکیه", "SK": "اسلواکی", "BE": "بلژیک", "CZ": "چک", "SI": "اسلوونی",
              "PL": "لهستان", "EU": "اتحادیهٔ اروپا", "DK": "دانمارک", "NO": "نروژ", "SE": "سوئد",
              "EE": "استونی", "AT-VIE": "وین", "FI-HEL": "هلسینکی"}


def native_rtl():
    """matplotlib ≥ 3.11 خودش شکل‌دهی و bidi را درست انجام می‌دهد؛ دوباره‌کاری آن را خراب می‌کند."""
    if "--reshape" in sys.argv:
        return False
    if "--no-reshape" in sys.argv:
        return True
    major, minor = (int(x) for x in matplotlib.__version__.split(".")[:2])
    return (major, minor) >= (3, 11)


def shape(txt):
    """شکل‌دهی و راست‌به‌چپ؛ در نسخه‌های قدیمی‌تر matplotlib با arabic-reshaper + python-bidi."""
    if not FA or native_rtl():
        return txt
    try:
        import arabic_reshaper
        from bidi.algorithm import get_display
        return get_display(arabic_reshaper.reshape(txt))
    except ImportError:
        print("هشدار: arabic-reshaper/python-bidi نصب نیست؛ برچسب فارسی ممکن است وارونه شود.", file=sys.stderr)
        return txt


def pick_font():
    have = {f.name for f in font_manager.fontManager.ttflist}
    for name in ("Vazirmatn", "Vazir", "Noto Naskh Arabic", "Noto Sans Arabic", "Sahel", "DejaVu Sans"):
        if name in have:
            plt.rcParams["font.family"] = name
            return name
    return None


def finish(fig, name, title, caption_lines):
    out = ROOT / "assets" / "figures"
    out.mkdir(parents=True, exist_ok=True)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(out / f"{name}.png", dpi=200)
    (out / f"{name}.caption.txt").write_text(
        f"{title}\n" + "\n".join(caption_lines) + f"\nتاریخ ساخت: {date.today().isoformat()}\n", encoding="utf8")
    print(out / f"{name}.png")


def bar(ax, labels, vals, statuses, horizontal=True):
    hatches = ["" if s in GOOD else "//" for s in statuses]
    fn = ax.barh if horizontal else ax.bar
    bars = fn(labels, vals)
    for b, h in zip(bars, hatches):
        b.set_hatch(h)
        b.set_edgecolor("black")
        b.set_linewidth(0.4)
    return bars


def metric_chart(metric):
    df = pd.read_csv(ROOT / "data" / "indicators.csv")
    df = df[df["metric"] == metric].copy()
    if not ALL:
        df = df[df["status"].isin(GOOD)]
    df["v"] = pd.to_numeric(df["value"].astype(str).str.replace("~", "", regex=False), errors="coerce")
    df = df.dropna(subset=["v"]).sort_values("v")
    if df.empty:
        sys.exit(f"هیچ ردیف قابل رسمی برای {metric} نیست (status؟ مقدار عددی؟)")
    units = sorted(set(df["unit"]))
    if len(units) > 1:
        sys.exit(f"واحدِ آمیخته در {metric}: {units}")
    years = sorted(set(df["year"].astype(str)))
    pick_font()
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    labels = [shape(FA_COUNTRY.get(c, c)) if FA else c for c in df["country"]]
    bar(ax, labels, df["v"], df["status"])
    title = FA_LABELS.get(metric, metric) if FA else metric
    ax.set_xlabel(shape(f"{title} ({units[0]})") if FA else f"{metric} ({units[0]})")
    src = "; ".join(sorted(set(df["source"].astype(str))))
    tiers = ", ".join(sorted(set(df["tier"].astype(str))))
    fig.text(0.01, 0.01, f"source: {src} | tier: {tiers} | year: {', '.join(years)}", fontsize=7)
    if (df["status"].isin(GOOD) == False).any():
        fig.text(0.99, 0.01, shape("هاشور = تأییدنشده") if FA else "hatched = unverified", fontsize=7, ha="right")
    finish(fig, metric, title,
           [f"منبع: {src}", f"tier: {tiers}", f"سال: {', '.join(years)}", f"تعریف: {'; '.join(sorted(set(df['definition'].astype(str))))}"])


def density_chart():
    df = pd.read_csv(ROOT / "data" / "geo.csv")
    df["a"] = pd.to_numeric(df["area_kkm2"].astype(str).str.replace("~", "", regex=False), errors="coerce")
    df["p"] = pd.to_numeric(df["pop_m"].astype(str).str.replace("~", "", regex=False), errors="coerce")
    df = df.dropna(subset=["a", "p"])
    df["d"] = df["p"] / df["a"] * 1000
    df = df.sort_values("d")
    pick_font()
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    labels = [shape(FA_COUNTRY.get(c, c)) if FA else c for c in df["country"]]
    bar(ax, labels, df["d"], df["status"])
    ax.set_xscale("log")
    ax.set_xlabel(shape(FA_LABELS["density"]) if FA else "persons per km² (total area, log scale)")
    fig.text(0.01, 0.01, "computed = pop_m / area_kkm2 × 1000 from data/geo.csv | basis: total area", fontsize=7)
    finish(fig, "density", "density",
           ["محاسبه: جمعیت ÷ مساحت کل از geo.csv", "مبنا: مساحت کل (نه خشکی)", "هاشور = ردیف تأییدنشده"])


if __name__ == "__main__":
    if "--density" in sys.argv:
        density_chart()
    else:
        metric_chart(args[0] if args else "income_gini_after_tax")
