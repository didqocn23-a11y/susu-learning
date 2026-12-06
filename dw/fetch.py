import re, html, glob, urllib.request, urllib.parse
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
CUT = datetime.now(timezone.utc) - timedelta(hours=30)
def get(u):
    try:
        u = urllib.parse.quote(u, safe=":/?&=%~#+,;@-._")
        return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=30).read().decode("utf-8", "replace")
    except Exception:
        return ""
def clean(s):
    s = s.replace("<![CDATA[", "").replace("]]>", "")
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
def when(s):
    try:
        s = s.strip()
        d = parsedate_to_datetime(s) if "," in s else datetime.fromisoformat(s.replace("Z", "+00:00"))
        return d if d.tzinfo else d.replace(tzinfo=timezone.utc)
    except Exception:
        return None
def tag(block, name):
    m = re.search(rf"<{name}[^>]*>(.*?)</{name}>", block, re.S)
    return clean(m.group(1)) if m else ""
def rss(u):
    items = re.findall(r"<item[ >].*?</item>", get(u), re.S)
    print(f"[source] {u} items={len(items)}")
    return [(tag(i, "title"), tag(i, "link"), when(tag(i, "pubDate") or tag(i, "dc:date"))) for i in items]
def section(u):
    out = []
    for h3 in re.findall(r"<h3[^>]*>(.*?)</h3>", get(u), re.S):
        m = re.search(r'href="(/de/[^"]*/(?:a|video)-\d+)"', h3)
        if m:
            out.append((clean(h3), "https://www.dw.com" + m.group(1), None))
    print(f"[source] {u} items={len(out)}")
    return out
prev = "".join(open(f, encoding="utf-8").read() for f in sorted(glob.glob("germany-study/daily/*.md"))[-2:])
seen, count = set(), {1: 0, 2: 0, 3: 0}
def take(tier, label, entries, limit):
    entries = sorted(entries, key=lambda e: e[2] or CUT, reverse=True)
    for title, url, date in entries:
        if count[tier] >= limit:
            return
        url = url.split("?")[0].split("#")[0]
        m = re.search(r"/(?:a|video)-(\d+)", url)
        key = m.group(1) if m else url
        if not title or not url or key in seen or title in prev or "ticker" in (title + url).lower():
            continue
        seen.add(key)
        if date and date < CUT:
            continue
        raw = get(url)
        d = re.search(r'"(?:datePublished|uploadDate)"\s*:\s*"([^"]+)"', raw)
        date = (when(d.group(1)) if d else None) or date
        if not date or date < CUT:
            continue
        if "tagesschau.de" in url:
            paras = re.findall(r'<p[^>]*class="[^"]*textabsatz[^"]*"[^>]*>(.*?)</p>', raw, re.S)
        else:
            a = re.search(r"<article[^>]*>(.*?)</article>", raw, re.S)
            paras = re.findall(r"<p[^>]*>(.*?)</p>", a.group(1) if a else raw, re.S)
        paras = [p for p in map(clean, paras) if len(p) >= 40][:4]
        if not paras:
            continue
        count[tier] += 1
        kst = date.astimezone(timezone(timedelta(hours=9))).strftime("%m-%d %H:%M")
        print(f"### [tier{tier}{label}] {title} ({kst} KST)\n{' '.join(paras)[:1200]}\n")
take(1, "", section("https://www.dw.com/de/wirtschaft/s-1503") + rss("https://rss.dw.com/rdf/rss-de-eco"), 12)
take(2, " Tagesschau", rss("https://www.tagesschau.de/wirtschaft/index~rss2.xml"), max(14 - count[1], 6))
need = 12 - count[1] - count[2]
if need > 0:
    take(3, " 탑뉴스", rss("https://rss.dw.com/rdf/rss-de-all"), need)
print(f"[collect] tier1 {count[1]}, tier2 {count[2]}, tier3 {count[3]}")
