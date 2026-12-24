#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
petloss_stories_build.py — 「펫로스 이야기」 모음 페이지(pilacademy/petloss-stories.html) 생성기
⭐ 2026-10-09 작가님 지시: 「블로그에 매일 올리는 펫로스 글을 연구소에도 차곡차곡 쌓아라 · 자동화해」
- 같은 글을 두 번 만들지 않는다: vet-notes.html 의 「긴 글」 가운데 펫로스 글(펫러스 안내가 붙은 글)만 골라
  이미 있는 개별 쪽(notes/<id>.html)으로 가는 목록을 만든다.
- 들어가는 길: vet-notes.html 필터 아래 한 줄 [STORIES:AUTO] · petloss.html 「펫로스 노트 모두 보기」 옆 링크
- sitemap.xml · llms.txt 에 [STORIES:AUTO] 구간
- 세트 폴더 밖에서 쓴 블로그 글은 마운트/SNS/_추가긴글/YYMMDD_n_제목.md 로 넣으면 vetnotes_build.py 가 긴 글로 싣는다.
사용: python3 petloss_stories_build.py <pilacademy>   (vetnotes_build.py 끝에서 note_pages_build.py 다음에 자동 호출)
"""
import os as _o, time as _t; _o.environ['TZ'] = 'Asia/Seoul'; getattr(_t,'tzset',lambda:None)()
import sys, re, json, html, os
SITE = "https://tothemoonpark-cpu.github.io/pilacademy/"
R = sys.argv[1]
E = html.escape
VN = os.path.join(R, "vet-notes.html")
s = open(VN, encoding="utf-8").read()

# 1) 펫로스 긴 글 모으기
items = []
for full, nid, inner in re.findall(r'(<article class="note" id="(b[^"]+)" data-kind="긴 글">(.*?)</article>)', s, re.S):
    if "petloss.html" not in inner and "petlus-shelter.html" not in inner:
        continue
    t = re.search(r"<h3>(.*?)</h3>", inner)
    if not t:
        continue
    title = html.unescape(re.sub(r"<[^>]+>", "", t.group(1))).strip()
    ps = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", x)))).strip()
          for x in re.findall(r"<p>(.*?)</p>", inner, re.S)]
    ps = [x for x in ps if x]
    summ = ps[0] if ps else ""
    for x in ps[1:]:
        if len(summ) >= 60: break
        summ += " " + x
    summ = (summ[:100] + "…") if len(summ) > 100 else summ
    d = re.match(r"b(\d{6})", nid).group(1)
    items.append(dict(nid=nid, d=d, title=title, summ=summ))
seen = set(); uniq = []
for it in items:
    if it["nid"] in seen: continue
    seen.add(it["nid"]); uniq.append(it)
items = sorted(uniq, key=lambda x: x["nid"], reverse=True)

# 2) 머리·머리글·꼬리는 vet-notes.html 에서 (note_pages_build.py 와 같은 방식 · 같은 폴더라 ../ 불필요)
head = s[s.find("<head>")+6:s.find("</head>")]
for pat in (r"\s*<title>.*?</title>", r'\s*<meta name="(?:description|keywords)"[^>]*>', r'\s*<link rel="canonical"[^>]*>',
            r'\s*<meta property="og:[^"]*"[^>]*>', r'\s*<meta name="twitter:[^"]*"[^>]*>', r'\s*<script type="application/ld\+json">.*?</script>'):
    head = re.sub(pat, "", head, flags=re.S)
head = re.sub(r"<style>\s*\.notes-wrap.*?</style>", "", head, flags=re.S)
header = s[s.find('<header role="banner">'):s.find("</header>")+9].replace(' aria-current="page"', '')
tail = s[s.find('<section class="pil-cta-band">'):s.rfind("</body>")]
tail = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", tail, flags=re.S)

URL = SITE + "petloss-stories.html"
TITLE = "펫로스 이야기 — 수의사가 답하는 반려동물 이별의 질문"
DESC = ("반려동물을 떠나보낸 보호자들이 자주 묻는 질문에 수의사 박근필이 연구와 지침을 찾아 답한 글 모음. "
        "펫로스 증후군(펫로스 신드롬), 안락사 뒤의 마음, 자녀에게 알리는 법, 떠난 아이에게 쓰는 편지까지 %d편." % len(items))
def label(d): return "%d년 %d월 %d일" % (2000 + int(d[:2]), int(d[2:4]), int(d[4:6]))
cards = "\n".join(
    '<li class="st-card"><p class="st-date">%s</p><h2><a href="notes/%s.html">%s</a></h2><p class="st-sum">%s</p><a class="st-go" href="notes/%s.html" aria-label="%s 읽기">읽기 →</a></li>'
    % (label(x["d"]), x["nid"], E(x["title"]), E(x["summ"]), x["nid"], E(x["title"])) for x in items)
ld = [{"@context": "https://schema.org", "@type": "CollectionPage", "name": TITLE, "description": DESC, "url": URL, "inLanguage": "ko",
       "author": {"@type": "Person", "name": "박근필", "jobTitle": "수의사 · 작가", "url": SITE + "author.html"},
       "publisher": {"@type": "Organization", "name": "박근필성장연구소", "url": SITE},
       "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": [
           {"@type": "ListItem", "position": i + 1, "url": SITE + "notes/%s.html" % x["nid"], "name": x["title"]} for i, x in enumerate(items)]}},
      {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
          {"@type": "ListItem", "position": 1, "name": "박근필성장연구소", "item": SITE},
          {"@type": "ListItem", "position": 2, "name": "펫로스 치유 글쓰기", "item": SITE + "petloss.html"},
          {"@type": "ListItem", "position": 3, "name": "펫로스 이야기", "item": URL}]}]
CSS = """<style>.stories{max-width:760px;margin:0 auto;padding:2rem 20px 3rem}.stories .crumb{display:block!important;position:static!important;background:none!important;padding:0!important;font-size:.85rem;color:#6b7280;margin-bottom:1rem}.stories .crumb a{color:inherit}.stories h1{font-size:1.6rem;line-height:1.45;margin:.3rem 0 .9rem}.stories .lead{line-height:1.85;font-size:16.5px;margin:0 0 1.6rem;color:#16181d}.st-list{list-style:none;margin:0;padding:0;display:grid;gap:14px}.st-card{border:1px solid #e3e7ea;border-radius:14px;padding:16px 18px;background:#fff}.st-date{margin:0 0 .35rem;font-size:13px;color:#6b7280}.st-card h2{font-size:1.1rem;line-height:1.5;margin:0 0 .45rem}.st-card h2 a{color:#16181d;text-decoration:none}.st-card h2 a:hover{text-decoration:underline}.st-sum{margin:0 0 .5rem;line-height:1.7;font-size:15px;color:#5b6066}.st-go{font-weight:700;color:#1f9d93;font-size:14.5px}.st-links{margin:2rem 0 0;padding-top:1.2rem;border-top:1px solid #e5e7eb;line-height:1.9}.st-links a{color:#1f9d93;font-weight:700}.help{margin:1.4rem 0 0;padding:10px 12px;background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;font-size:13.5px;line-height:1.6;color:#7c2d12}.help a{color:#7c2d12;font-weight:700}.pil-skip{position:absolute;left:-9999px;top:0;z-index:9999;background:#16181d;color:#fff;padding:10px 16px;font-weight:700}.pil-skip:focus{left:0}</style>"""
page = f'''<!DOCTYPE html>
<html lang="ko">
<head>
    <title>펫로스 이야기 — 수의사가 답하는 반려동물 이별의 질문 | 박근필성장연구소</title>
    <meta name="description" content="{E(DESC)}">
    <meta name="keywords" content="펫로스,펫로스 증후군,펫로스 신드롬,반려동물 상실,반려동물 안락사,무지개다리,펫러스,PETLUS,수의사 박근필">
    <link rel="canonical" href="{URL}">
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="박근필성장연구소">
    <meta property="og:title" content="{E(TITLE)}">
    <meta property="og:description" content="{E(DESC)}">
    <meta property="og:image" content="{SITE}photo-petloss.jpg">
    <meta property="og:url" content="{URL}">
    <meta property="og:locale" content="ko_KR">
    <meta name="twitter:card" content="summary_large_image">
{head}
    <script type="application/ld+json">{json.dumps(ld[0], ensure_ascii=False)}</script>
    <script type="application/ld+json">{json.dumps(ld[1], ensure_ascii=False)}</script>
    {CSS}
</head>
<body>
<a class="pil-skip" href="#main-content">본문 바로가기</a>
{header}
<main role="main" class="stories">
<nav class="crumb" aria-label="현재 위치"><a href="index.html">박근필성장연구소</a> › <a href="petloss.html">펫로스 치유 글쓰기</a> › 펫로스 이야기</nav>
<h1 id="main-content">펫로스 이야기</h1>
<p class="lead">반려동물을 떠나보낸 보호자분들이 진료실에서 자주 물으시는 질문이 있습니다.<br>
「이 정도로 슬픈 게 정상인가요?」, 「제가 결정한 게 맞았을까요?」<br>
그 질문마다 수의사 박근필이 연구와 지침을 찾아 답한 글을 모았습니다.<br>
매일 한 편씩 늘어납니다. 지금까지 {len(items)}편입니다.</p>
<div class="stat-row">
<div class="stat-chip"><b>{len(items)}편</b><span>지금까지 모은 펫로스 이야기</span></div>
<div class="stat-chip"><b>매일 1편</b><span>새 글이 늘어납니다</span></div>
<div class="stat-chip"><b>연구와 지침</b><span>찾아서 답한 글만 모았습니다</span></div>
</div>
<ul class="st-list">
{cards}
</ul>
<p class="help">이 글들은 상담이나 치료를 대신하지 않습니다. 사랑의전화복지재단 펫로스 상담 <a href="tel:15662525">1566-2525</a>에서 이야기를 들어 줍니다. 마음이 많이 힘드실 때는 24시간 위기상담전화 <a href="tel:109">109</a>, 정신건강위기상담 <a href="tel:15770199">1577-0199</a>(24시간)로 먼저 연락해 주세요.</p>
<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#1f9d93" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="display:block;margin:1.6rem auto 0"><path d="M12 21s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 11c0 5.6-7 10-7 10z"/></svg>
<p class="st-links">이름 없이 떠난 아이에게 편지를 남기는 곳 — <a href="petlus-shelter.html">펫러스 쉼터</a><br>
마음을 회복하는 4주 — <a href="petloss.html">펫로스 치유 글쓰기(펫러스, PETLUS)</a><br>
짧은 펫로스 노트까지 모두 보기 — <a href="vet-notes.html#k=펫로스">수의사의 반려동물 노트</a></p>
</main>
{tail}
</body>
</html>
'''
fn = os.path.join(R, "petloss-stories.html")
old = open(fn, encoding="utf-8").read() if os.path.exists(fn) else None
if old != page:
    open(fn, "w", encoding="utf-8").write(page)

# 3) 들어가는 길 — vet-notes.html (매번 새로 만들어지므로 매번 다시 넣는다)
VS, VE = "<!-- [STORIES:AUTO] -->", "<!-- [/STORIES:AUTO] -->"
vblock = VS + '<p style="margin:.4rem 0 1rem;font-size:15px"><a href="petloss-stories.html" style="color:#1f9d93;font-weight:700">블로그 펫로스 긴 글만 모아 보기 — 펫로스 이야기 %d편 →</a></p>' % len(items) + VE
if VS in s:
    s2 = re.sub(re.escape(VS) + r".*?" + re.escape(VE), lambda m: vblock, s, flags=re.S)
else:
    k = s.find('<p class="notes-count"')
    s2 = s[:k] + vblock + s[k:] if k > 0 else s
if s2 != s:
    open(VN, "w", encoding="utf-8").write(s2)
# petloss.html — 「펫로스 노트 모두 보기」 옆
PL = os.path.join(R, "petloss.html")
pl = open(PL, encoding="utf-8").read()
if "petloss-stories.html" not in pl:
    anchor = '<a href="vet-notes.html#k=펫로스">펫로스 노트 모두 보기 →</a>'
    if anchor in pl:
        pl = pl.replace(anchor, anchor + '<a href="petloss-stories.html">수의사가 답한 펫로스 이야기 →</a>', 1)
        open(PL, "w", encoding="utf-8").write(pl)
    else:
        print("⚠️ petloss.html 에서 링크 넣을 자리를 못 찾음 — 손으로 확인")

# 4) sitemap · llms
today = _t.strftime("%Y-%m-%d")
SM = os.path.join(R, "sitemap.xml"); sm = open(SM, encoding="utf-8").read()
SS, SE = "<!-- [STORIES:AUTO] -->", "<!-- [/STORIES:AUTO] -->"
lastmod = ("20%s-%s-%s" % (items[0]["d"][:2], items[0]["d"][2:4], items[0]["d"][4:6])) if items else today
sb = SS + "\n  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n  " % (URL, lastmod) + SE
sm2 = re.sub(re.escape(SS) + r".*?" + re.escape(SE), lambda m: sb, sm, flags=re.S) if SS in sm else sm.replace("</urlset>", "  " + sb + "\n</urlset>")
if sm2 != sm: open(SM, "w", encoding="utf-8").write(sm2)
LL = os.path.join(R, "llms.txt"); ll = open(LL, encoding="utf-8").read()
lb = SS + "\n## 펫로스 이야기 — 수의사가 답하는 반려동물 이별의 질문 (%d편)\n- 모음: %s\n" % (len(items), URL) + \
     "\n".join("- %s: %snotes/%s.html" % (x["title"], SITE, x["nid"]) for x in items) + "\n" + SE
ll2 = re.sub(re.escape(SS) + r".*?" + re.escape(SE), lambda m: lb, ll, flags=re.S) if SS in ll else ll.rstrip() + "\n\n" + lb + "\n"
if ll2 != ll: open(LL, "w", encoding="utf-8").write(ll2)
print("펫로스 이야기 %d편 · petloss-stories.html · vet-notes/petloss 링크 · sitemap·llms 갱신" % len(items))
for x in items: print(" ", x["nid"], x["title"])
