# نقش: خط لولهٔ ادعا (پیش‌نویس ← نهایی)

## نشانه‌گذاری (همه نامرئی در خروجی)
| نشانه | کاربرد |
|---|---|
| `[[C-12]]` | بعد از جمله/عبارتِ دارای عدد یا ادعای مستند؛ id از `data/claims.csv` |
| `<!--F-->` `<!--A-->` `<!--O-->` `<!--S-->` | برچسب بند: واقعیت / تحلیل / نظر / صحنه |
| `<!--role:X-->` | بعد از هر H2 (و scene پس از `---`؛ box، appendix، bridge، question) |
| `<!--draft-only-->…<!--/draft-only-->` | متای پیش‌نویس (راهنما، یادداشت راستی‌آزمایی، وضعیت داده، تذکرِ «تا تأیید نشود…»)؛ حذف در final |
| `<!--footnotes-->` | محل پانویس‌های خودکار (پیش‌فرض: انتها) |

## وضعیت‌ها (`data/status-vocab.csv`)
verified | verified-soft | derived | illustrative | confirmed-gap | unverified | needs-primary | stale | lead-only | conflict-* | corrected | rejected | rejected-unit.
- **مجاز در final:** verified، confirmed-gap، illustrative، derived (اگر ورودی‌ها مجازند؛ ورودی‌ها در ستون `source` به شکل `C-11` یا `geo:NL` آمده‌اند).
- **با `--allow-soft`:** verified-soft و conflict-* (پیش‌بازبینی).
- **هرگز در نثر:** corrected، rejected، rejected-unit.
- **⚑ خودکار** در `build` پیش‌نویس برای unverified، needs-primary، stale، lead-only، conflict.

## دستورها
```
python3 -I scripts/chapter_tool.py lint  فصل.md                  # چک پیش‌نویس
python3 -I scripts/chapter_tool.py build فصل.md -o out.md        # پیش‌نویس با ⚑ و پانویس
python3 -I scripts/chapter_tool.py build فصل.md --show-labels    # بازبین: برچسب بندها آشکار
python3 -I scripts/chapter_tool.py lint  فصل.md --final          # دروازهٔ نهایی
python3 -I scripts/chapter_tool.py build فصل.md --final -o final.md
python3 -I scripts/check_derived.py density | ratio A B
```
`lint` خطاهای E (کد خروج ۱): حروف غیرفارسی، ي/ك عربی، ارقام عربی، لاتینِ خارج از فهرست، فهرست/جدول در بدنه، id ناشناخته یا ممنوع؛ و در final: ⚑، ادعای غیرمجاز، عدد بی‌برچسب، نقش گمشده، نشت متای پیش‌نویس. هشدارها W: نیم‌فاصله، رقم در نثر، «آن‌ها»، عبارت اداری، طول جمله/بند، طول صحنه، بند بی‌برچسب.

## ارتقای ادعا تا نهایی
۱. منبع اولیه را باز کن؛ ردیف را کامل کن (`source`, `ref_detail`, `url`, `year`, `definition`).
۲. status را `verified` کن؛ اگر منبع دوم مستقل یا تعریف نامطابق، `conflicts.csv`.
۳. اگر تأیید ممکن نشد: جمله را بازنویسی کن (کیفی، با «پرسشِ باز این است…») یا حذف؛ **عدد تأییدنشده به نهایی نمی‌رود**.
۴. `lint --final` تا PASS؛ سپس `build --final`.

## خطاهای آموخته‌شده (از پایلوت ۰٫۱)
واژهٔ بیگانه لای متن؛ املای اشتباهِ نامِ مالیات؛ سال قانون؛ تراکمی که با جدول نمی‌خواند؛ عددِ تأییدنشدهٔ بی‌⚑ (جمعیت و مساحت ایران)؛ ارجاعِ پانویس به جملهٔ نامرتبط؛ واژهٔ تعریف‌نشده («افقی‌سازی»). همهٔ این‌ها اکنون یا lint یا بازمحاسبه یا بازبینی قاعده‌مند می‌گیرد.


## بریف
بریف از همان `claims.csv` تغذیه می‌شود: ادعای L1 باید verified/confirmed-gap/derived باشد؛ ادعای ضعیف فقط در L2 و L3 با برچسب «نیازمند تأیید». `build --brief` پانویس را می‌سازد؛ lint فصل اجرا نمی‌شود، `lint_brief.py` اجرا می‌شود (۱۷).
