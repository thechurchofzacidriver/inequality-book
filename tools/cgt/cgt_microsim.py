# -*- coding: utf-8 -*-
"""ریزشبیه‌سازی مالیات بر عایدی سرمایه — قانون سوداگری و سفته‌بازی (۱۴۰۴/۰۴/۰۸)، خوانش فصل ۴.
واحد: تومان. سال پیش‌فرض: ۱۴۰۵. نشان READING = خوانش متن، نیازمند امضای حقوق‌دان."""
from dataclasses import dataclass
import csv, math, os

ART84 = 480_000_000                                   # معافیت سالانه ماده ۸۴ (۱۴۰۵ — تأیید با قانون بودجه)
BRACKETS = [(400e6, .15), (800e6, .20), (math.inf, .25)]  # ماده ۱۳۱، پلکانی حاشیه‌ای
TOP, SHORT_PREMIUM = .25, .10                         # <۱ سال: بالاترین نرخ + ۱۰ واحد (READING)
LAG, HALF_END = 2, 5                                  # تعدیل از ۲ سال پس از تملک؛ نصف برای ۲–۵ (READING)

def tax_prog(x):
    t = lo = 0.0
    for hi, r in BRACKETS:
        if x <= lo: break
        t += (min(x, hi) - lo) * r; lo = hi
    return t

@dataclass
class Sale:
    purchase: float; sale: float; years: float; inflation: float
    mode: str = "law"                                 # law | reform
    exempt_main_home: bool = False
    registered_rental_total: float = 0.0              # کسر اجاره ثبت‌شده، سقف ۵۰٪ سود (READING)
    nonres_extra: bool = False                        # غیرمسکونی >۲سال: تا ۱۰×ماده۸۴، یک‌بار/۵سال
    transfer_tax_paid: float = 0.0                    # مالیات نقل‌وانتقال همان دارایی
    exemption_left: float = ART84                     # مانده‌ی معافیت سالانه‌ی فروشنده

def simulate(s: Sale):
    if s.exempt_main_home:
        return dict(tax=0.0, taxable=0.0, base=0.0, payable=0.0)
    g = 1 + s.inflation; cpi_sale = g ** s.years
    if s.mode == "law":
        if s.years < LAG: basis = s.purchase
        else:
            ded = s.purchase * (cpi_sale / g**LAG - 1)
            if s.years < HALF_END: ded *= .5
            basis = s.purchase + ded
    else:  # reform: کسر کامل از روز خرید برای بلندمدت (≥۱ سال)
        basis = s.purchase * cpi_sale if s.years >= 1 else s.purchase
    gain = s.sale - basis
    if gain <= 0: return dict(tax=0.0, taxable=0.0, base=0.0, payable=0.0)  # زیان: ماده ۴۹ تبصره ۳ و ۸
    gain -= min(s.registered_rental_total, .5 * gain)      # ماده ۴۷ الف تبصره ۳
    if s.nonres_extra and s.years > 2: gain -= min(10 * ART84, gain)
    base = gain                                       # پایه پیش از معافیت سالانه
    if s.years < 1:                                   # ماده ۴۹ تبصره ۹: مانده‌ی معافیت سال برای کوتاه‌مدت هم
        taxable = max(0.0, gain - s.exemption_left); tax = taxable * (TOP + SHORT_PREMIUM)
    else:
        taxable = max(0.0, gain - s.exemption_left); tax = tax_prog(taxable)
    payable = tax
    if s.years >= 1 and s.transfer_tax_paid > 0:      # ماده ۴۹ تبصره ۵: بیشتر بود → غیرمشمول؛ وگرنه علی‌الحساب
        if s.transfer_tax_paid > tax: tax = payable = 0.0
        else: payable = tax - s.transfer_tax_paid
    return dict(tax=tax, taxable=taxable, base=base, payable=payable)

def selftest():
    for pi, want in [(.15, .244), (.25, .36), (.40, .49), (.60, .609), (.768, .68)]:
        sale = 100 * (1+pi)**6
        got = simulate(Sale(100, sale, 6, pi))["base"] / sale
        assert abs(got - want) < .01, (pi, got, want)
    r4 = simulate(Sale(2e9, 2e9*1.4**4, 4, .40)); r6 = simulate(Sale(2e9, 2e9*1.4**6, 6, .40))
    assert abs(r4["tax"] - 1.00e9) < 2e7 and abs(r6["tax"] - 1.66e9) < 2e7
    assert simulate(Sale(2e9, 2e9*1.4**6, 6, .40, mode="reform"))["tax"] == 0
    sale = 2e9 * (1.4*1.1)**5                          # سود واقعی ۱۰٪/سال، ۵ سال
    assert simulate(Sale(2e9, sale, 5, .40, mode="reform"))["tax"] > 0
    assert simulate(Sale(1e9, 1.3e9, .5, .4))["tax"] == 0                  # سود ۳۰۰م < مانده‌ی معافیت
    assert abs(simulate(Sale(1e9, 2e9, .5, .4, exemption_left=0))["tax"] - 3.5e8) < 1
    x = simulate(Sale(2e9, 2e9*1.4**6, 6, .4, transfer_tax_paid=1e8)); assert abs(x["tax"] - x["payable"] - 1e8) < 1
    print("SELFTEST PASS")

if __name__ == "__main__":
    selftest()
    rows = []
    for pi in [.15, .25, .40, .60, .768]:
        for real, h in [(r, h) for r in [0.0, .05, .10] for h in [1, 2, 3, 4, 5, 6, 10]]:
            sale = 2e9 * ((1+pi)*(1+real))**h
            L = simulate(Sale(2e9, sale, h, pi)); R = simulate(Sale(2e9, sale, h, pi, mode="reform"))
            rows.append(dict(inflation=pi, real_growth=real, years=h, base_share_law=round(L["base"]/sale, 4),
                             tax_law_million=round(L["tax"]/1e6, 1), tax_reform_million=round(R["tax"]/1e6, 1)))
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cgt_grid.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("grid → cgt_grid.csv")