#!/usr/bin/env python3
"""خودآزمون ابزارها:  python3 -I scripts/selftest.py   (کد خروج ۰ = همه سالم)"""
import subprocess, sys, re
from pathlib import Path
R = Path(__file__).resolve().parent.parent
def run(*a):
    p = subprocess.run([sys.executable, "-I", *map(str, a)], capture_output=True, text=True, cwd=R)
    return p.returncode, p.stdout + p.stderr
fails = []
def check(name, cond):
    print(("ok  " if cond else "FAIL"), name)
    if not cond: fails.append(name)
rc, _ = run("scripts/check_data.py"); check("check_data پاس", rc == 0)
rc, out = run("scripts/chapter_tool.py", "lint", "tests/defects.md")
codes = set(re.findall(r"^[EW] (\S+)", out, re.M))
want = {"latin-in-prose", "foreign-script", "arabic-letters", "list-in-body", "unknown-claim", "banned-phrase", "ambiguous-they", "zwnj-mi", "zwnj-suffix", "number-without-claim", "missing-role", "rial-toman-mixed"}
check("defects: همهٔ عیب‌ها گرفته شد " + str(sorted(want - codes)), want <= codes and rc == 1)
rc, out = run("scripts/chapter_tool.py", "lint", "tests/clean.md", "--final"); check("clean در final پاس", rc == 0)
rc, out = run("scripts/chapter_tool.py", "lint", "assets/exemplar-ch02-land-v0.2.md"); check("exemplar در draft پاس", rc == 0)
rc, out = run("scripts/chapter_tool.py", "lint", "assets/exemplar-ch02-land-v0.2.md", "--final"); check("exemplar در final رد می‌شود (ادعای تأییدنشده)", rc == 1 and "claim-not-final" in out)
rc, out = run("scripts/lint_brief.py", "tests/brief-sample.md"); check("بریف نمونه پاس", rc == 0)
rc, out = run("scripts/lint_brief.py", "tests/brief-defects.md")
bw = {"no-disclaimer", "banned-phrase", "l1-crossref", "l1-unsourced-number", "l1-norm-label", "l1-conf-label", "l3-norm", "l3-enforce"}
check("عیب‌های بریف گرفته شد " + str(sorted(bw - set(re.findall(r"^E (\S+)", out, re.M)))), rc == 1 and bw <= set(re.findall(r"^E (\S+)", out, re.M)))
rc, out = run("scripts/chapter_tool.py", "build", "tests/brief-sample.md", "--brief"); check("build --brief", rc == 0 and "منابع" in out)
rc, out = run("scripts/check_derived.py", "density"); check("چگالی‌ها سازگارند", rc == 0)
import shutil, tempfile, os
rc, out = run("scripts/staleness.py", "check", "--claims", "tests/stale-claims.csv", "--today", "2026-12-02")
check("staleness: کهنه و بی‌تاریخ گرفته شد، تازه نه", "E stale-claim T-01" in out and "W undated-claim T-02" in out and "T-03" not in out and rc == 0)
rc, out = run("scripts/staleness.py", "check", "--final", "--claims", "tests/stale-claims.csv", "--today", "2026-12-02"); check("staleness --final رد می‌کند", rc == 1)
tmp = tempfile.mkdtemp(); cp = os.path.join(tmp, "c.csv"); shutil.copy(R / "tests/stale-claims.csv", cp)
rc, _ = run("scripts/staleness.py", "stamp", "T-02", "2026-12-02", "--claims", cp); rc2, out = run("scripts/staleness.py", "check", "--claims", cp, "--today", "2026-12-02")
check("stamp تاریخ را می‌نویسد", rc == 0 and "undated-claim T-02" not in out)
rc, _ = run("scripts/staleness.py", "mark-stale", "--apply", "--claims", cp, "--today", "2026-12-02"); rc2, out = run("scripts/staleness.py", "check", "--claims", cp, "--today", "2026-12-02")
import csv as _csv
st = {r["id"]: r["status"] for r in _csv.DictReader(open(cp, encoding="utf8", newline=""))}
check("mark-stale --apply: T-01 کهنه stale شد، T-03 تازه verified ماند", st.get("T-01") == "stale" and st.get("T-03") == "verified")
rc, out = run("scripts/fact_pack.py"); check("fact_pack: ردیف مجاز هست و derived با ورودی تأییدنشده نیست", rc == 0 and "C-01" in out and "C-13" not in out)
rc, out = run("scripts/fact_pack.py", "--geo", "ZZ"); check("fact_pack: فیلتر بی‌نتیجه صریحاً خالی می‌گوید", "بسته خالی است" in out)
rc, out = run("scripts/chapter_tool.py", "build", "tests/brief-sample.md", "--brief", "-o", os.path.join(tmp, "b.md"))
rc, out = run("scripts/export_html.py", os.path.join(tmp, "b.md"), "-o", os.path.join(tmp, "b.html"))
check("export_html: RTL و خودکفا", rc == 0 and 'dir="rtl"' in open(os.path.join(tmp, "b.html"), encoding="utf8").read())
print("نتیجه:", "FAIL" if fails else "PASS"); sys.exit(1 if fails else 0)
