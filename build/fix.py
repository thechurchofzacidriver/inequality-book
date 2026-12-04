import re
def ortho(s):
    return ''.join(p if p.startswith('http') else re.sub('ه‌?ٔ|ۀ','ه‌ی',p) for p in re.split(r'(https?://[^\s"<>؛]+)',s))
def travel(s):
    for a,b in [('آن‌چه همراه یک قانون خارجی سفر نمی‌کند','آن‌چه همراه یک قانون خارجی منتقل نمی‌شود'),
                ('که همراه متن قانون سفر نمی‌کند','که با متن قانون منتقل نمی‌شود'),
                ('از کشوری به کشور دیگر سفر می‌کند','را از کشوری به کشور دیگر می‌برند')]:
        if a.startswith('از کشوری'): s=s.replace('وقتی «کنترل اجاره» '+a,'وقتی «کنترل اجاره» '+b)
        else: s=s.replace(a,b)
    return s
