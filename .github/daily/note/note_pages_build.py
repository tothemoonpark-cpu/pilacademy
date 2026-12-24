#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
note_pages_build.py — 반려동물 노트 개별 쪽 생성기 (2026-09-29 신설 · 9/26 밤작업 시제품을 정식 도구로)
⭐ 작가님 2026-09-29 「반영하면 좋을 점들은 모두 즉시 반영」 — pet-loss.kr 분석 1·3·4번
   노트가 vet-notes.html 한 주소 안에만 있어 검색·AI 답변이 「이 글 한 편」을 가리킬 주소가 없었다.
사용: python3 note_pages_build.py <pilacademy>   (vetnotes_build.py 끝에서 자동 호출)
- vet-notes.html 의 <article class="note" id="n…|b…"> 하나마다 notes/<id>.html
- 쪽마다: 제목·설명·대표 이미지 · BlogPosting+빵부스러기 구조화 데이터 · 글 주소 복사 · 관련 글(같은 분류 최근 3) · 같은 날 쓴 노트
  · 펫로스는 위기 안내(쉼터 정본 문구) · 본문 바로가기
- sitemap.xml 의 NOTES 구간, llms.txt 의 NOTES 구간을 새로 쓴다
"""
import os as _o, time as _t; _o.environ['TZ'] = 'Asia/Seoul'; getattr(_t,'tzset',lambda:None)()
import sys, re, json, html, os
SITE = "https://tothemoonpark-cpu.github.io/pilacademy/"
R = sys.argv[1]
src = os.path.join(R, "vet-notes.html")
s = open(src, encoding="utf-8").read()
E = html.escape
def rel(x):   # 한 칸 아래(notes/)에서 쓰도록 상대 주소 앞에 ../
    return re.sub(r'(\b(?:href|src|content|action)=")(?!https?:|mailto:|tel:|#|/|data:|\.\./|javascript:)([^"]+")', r'\1../\2', x)
head = s[s.find("<head>")+6:s.find("</head>")]
for pat in (r"\s*<title>.*?</title>", r'\s*<meta name="(?:description|keywords)"[^>]*>', r'\s*<link rel="canonical"[^>]*>',
            r'\s*<meta property="og:[^"]*"[^>]*>', r'\s*<meta name="twitter:[^"]*"[^>]*>', r'\s*<script type="application/ld\+json">.*?</script>'):
    head = re.sub(pat, "", head, flags=re.S)
head = re.sub(r"<style>\s*\.notes-wrap.*?</style>", "", head, flags=re.S)   # 목록 전용 CSS는 뺀다
head = rel(head)
header = rel(s[s.find('<header role="banner">'):s.find("</header>")+9]).replace(' aria-current="page"', '')
tail = s[s.find('<section class="pil-cta-band">'):s.rfind("</body>")]
tail = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', "", tail, flags=re.S)
tail = rel(tail)
# ⛔ 2026-09-29 rel() 이 검색 스크립트 안의 링크 조립(href="'+d.u+'")에도 ../ 를 붙여 칼럼(바깥 주소) 결과가 깨졌다 → 바깥 주소는 그대로, 사이트 안 주소만 ../
tail = tail.replace("href=\"../'+d.u+'\"", "href=\"'+(/^https?:/.test(d.u)?d.u:'../'+d.u)+'\"")
# ⛔ 검색 색인은 사이트 뿌리에 있다
tail = tail.replace("fetch('search-index.json')", "fetch('../search-index.json')")
head = head.replace("fetch('search-index.json')", "fetch('../search-index.json')")
arts = re.findall(r'(<article class="note" id="([nb])(\d{6}(?:_\d+)?)([^"]*)"[^>]*>(.*?)</article>)', s, re.S)
items = []
for full, pre, d, rest, inner in arts:
    nid = pre + d + rest
    t = re.search(r"<h3>(.*?)</h3>", inner)
    if not t: continue
    kind = re.search(r'<p class="kind">(.*?)</p>', inner)
    tp = re.search(r'data-topic="([^"]*)"', full[:400])
    items.append(dict(full=full, nid=nid, d=d[:6], inner=inner, title_h=t.group(1), topic=html.unescape(tp.group(1)) if tp and tp.group(1) else "",
                      title=html.unescape(re.sub(r"<[^>]+>", "", t.group(1))), kind=html.unescape(kind.group(1)) if kind else ""))
out = os.path.join(R, "notes"); os.makedirs(out, exist_ok=True)
HELP = ('<p class="help">이 글은 상담이나 치료를 대신하지 않습니다. 마음이 많이 힘드실 때는 24시간 위기상담전화 '
        '<a href="tel:109">109</a>, 정신건강위기상담 <a href="tel:15770199">1577-0199</a>(24시간)로 먼저 연락해 주세요.</p>')
CSS = """<style>.one-note{max-width:680px;margin:0 auto;padding:2rem 20px 3rem}.one-note .crumb{display:block!important;position:static!important;background:none!important;padding:0!important;font-size:.85rem;color:#6b7280;margin-bottom:1rem}.one-note .crumb a{color:inherit}.one-note .kind{display:inline-block;font-size:13px;font-weight:700;color:#1f9d93;background:#e6f5f3;border-radius:999px;padding:2px 12px;margin:0}.one-note .note-title{font-size:1.5rem;line-height:1.45;margin:.5rem 0 .6rem}.one-note .date{font-size:.9rem;color:#6b7280;margin:0 0 1rem}.one-note img{display:block;max-width:100%;height:auto;border-radius:12px;margin:.4rem 0 1rem}.one-note .note-body p{line-height:1.85;margin:0 0 1rem;font-size:16.5px}.one-note .note-body h4{font-size:1.1rem;margin:2rem 0 .5rem}.one-note .next{margin:1.2rem 0 0;padding-top:.8rem;border-top:1px dashed #e3e7ea;font-size:14.5px;color:#5b6066}.one-note .next a{color:#1f9d93;font-weight:700}.help{margin:12px 0 0;padding:10px 12px;background:#fff7ed;border:1px solid #fed7aa;border-radius:10px;font-size:13.5px;line-height:1.6;color:#7c2d12}.help a{color:#7c2d12;font-weight:700}.note-tools{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:14px 0 0;font-size:14px}.note-tools a{color:#1f9d93;font-weight:700}.copy-url{border:1px solid #e3e7ea;background:#fff;border-radius:999px;padding:5px 14px;font-size:13.5px;cursor:pointer}.copy-url.done{background:#e6f5f3;color:#1f9d93}.one-note .more{margin-top:2.2rem;border-top:1px solid #e5e7eb;padding-top:1.2rem}.one-note .more h2{font-size:1.02rem;margin:1.2rem 0 .6rem}.one-note .more li{margin:.4rem 0;line-height:1.5}.one-note .back{display:inline-block;margin-top:1.4rem;font-weight:700;color:#1f9d93}.pil-skip{position:absolute;left:-9999px;top:0;z-index:9999;background:#16181d;color:#fff;padding:10px 16px;font-weight:700}.pil-skip:focus{left:0}</style>"""
COPYJS = """<script>document.addEventListener('click',function(e){var b=e.target.closest&&e.target.closest('.copy-url');if(!b)return;var u=b.getAttribute('data-url');(navigator.clipboard?navigator.clipboard.writeText(u):Promise.reject()).then(function(){b.textContent='복사했습니다';b.classList.add('done');},function(){window.prompt('아래 주소를 복사해 주세요',u);});});</script>"""
made = []
for it in items:
    nid, d, inner, title, kind = it["nid"], it["d"], it["inner"], it["title"], it["kind"]
    body = re.search(r'<div class="note-body">(.*?)</div>', inner, re.S)
    # 검색 설명문(2026-09-30 AEO): <br> 을 띄어쓰기로 · 첫 문단이 짧으면(60자 미만) 다음 문단을 이어 붙여 80자 이상으로
    _ps = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", x)))).strip()
           for x in re.findall(r"<p>(.*?)</p>", body.group(1), re.S)] if body else []
    _ps = [x for x in _ps if x]
    first = _ps[0] if _ps else title
    for _x in _ps[1:]:
        if len(first) >= 60: break
        first = first + " " + _x
    desc = (first[:110] + "…") if len(first) > 110 else first
    img = re.search(r'<img src="([^"]+)"', inner)
    img_abs = SITE + img.group(1) if img else SITE + "og-image-261223.png"
    iso = "20%s-%s-%s" % (d[:2], d[2:4], d[4:6])
    url = SITE + "notes/%s.html" % nid
    ld = [{"@context": "https://schema.org", "@type": "BlogPosting", "headline": it["topic"] or title, "alternativeHeadline": title, "description": desc,
           "datePublished": iso, "dateModified": iso, "inLanguage": "ko", "image": img_abs, "url": url, "mainEntityOfPage": url,
           "author": {"@type": "Person", "name": "박근필", "jobTitle": "수의사 · 작가", "url": SITE + "author.html"},
           "publisher": {"@type": "Organization", "name": "박근필성장연구소", "url": SITE},
           "isPartOf": {"@type": "Blog", "name": "수의사의 반려동물 노트", "url": SITE + "vet-notes.html"}, "articleSection": kind},
          {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
           {"@type": "ListItem", "position": 1, "name": "박근필성장연구소", "item": SITE},
           {"@type": "ListItem", "position": 2, "name": "수의사의 반려동물 노트", "item": SITE + "vet-notes.html"},
           {"@type": "ListItem", "position": 3, "name": title, "item": url}]}]
    a = inner.replace("<h3>", '<h1 class="note-title" id="main-content">', 1).replace("</h3>", "</h1>", 1).replace(' loading="lazy"', "", 1)
    a = re.sub(r'<p class="note-tools">.*?</p>', "", a, flags=re.S)
    a = re.sub(r'<p class="help">.*?</p>', "", a, flags=re.S)
    a = rel(a)
    tools = '<p class="note-tools"><button type="button" class="copy-url" data-url="%s">글 주소 복사</button></p>' % url
    helpbox = HELP if (kind == "펫로스" or "petloss.html" in inner) else ""
    same_kind = [x for x in items if x["kind"] == kind and x["nid"] != nid][:3]
    same_day = [x for x in items if x["d"] == d and x["nid"] != nid and x not in same_kind][:6]
    li = lambda L: "".join('<li><a href="%s.html">%s</a></li>' % (x["nid"], E(x["title"])) for x in L)
    more = ""
    if same_kind: more += "<h2>관련 글 — %s</h2><ul>%s</ul>" % (E(kind), li(same_kind))
    if same_day: more += "<h2>같은 날 쓴 노트</h2><ul>%s</ul>" % li(same_day)
    page = f'''<!DOCTYPE html>
<html lang="ko">
<head>
    <title>{E(it["topic"] or title)} | 수의사의 반려동물 노트 · 박근필성장연구소</title>
    <meta name="description" content="{E(desc)}">
    <link rel="canonical" href="{url}">
    <meta property="og:type" content="article">
    <meta property="og:site_name" content="박근필성장연구소">
    <meta property="og:title" content="{E(it["topic"] or title)}">
    <meta property="og:description" content="{E(desc)}">
    <meta property="og:image" content="{img_abs}">
    <meta property="og:url" content="{url}">
    <meta property="og:locale" content="ko_KR">
    <meta property="article:published_time" content="{iso}">
    <meta name="twitter:card" content="summary_large_image">
{head}
    <script type="application/ld+json">{json.dumps(ld[0], ensure_ascii=False)}</script>
    <script type="application/ld+json">{json.dumps(ld[1], ensure_ascii=False)}</script>
    {CSS}
</head>
<body>
<a class="pil-skip" href="#main-content">본문 바로가기</a>
{header}
<main role="main" class="one-note">
<nav class="crumb" aria-label="현재 위치"><a href="../index.html">박근필성장연구소</a> › <a href="../vet-notes.html">수의사의 반려동물 노트</a> › {E(kind)}</nav>
<p class="date">{int(d[2:4])}월 {int(d[4:6])}일 · 수의사 박근필</p>
{a}
{helpbox}
{tools}
<section class="more">{more}
<a class="back" href="../vet-notes.html#{nid}">← 노트 전체 보기</a></section>
</main>
{tail}
{COPYJS}
</body>
</html>
'''
    fn = os.path.join(out, nid + ".html")
    old = open(fn, encoding="utf-8").read() if os.path.exists(fn) else None
    if old != page:
        open(fn, "w", encoding="utf-8").write(page)
    made.append((nid, it["topic"] or title, iso, kind))
# sitemap NOTES 구간
SM, SS, SE = os.path.join(R, "sitemap.xml"), "<!-- [NOTES:AUTO] -->", "<!-- [/NOTES:AUTO] -->"
sm = open(SM, encoding="utf-8").read()
block = SS + "\n" + "\n".join("  <url><loc>%snotes/%s.html</loc><lastmod>%s</lastmod></url>" % (SITE, n, iso) for n, _, iso, _ in made) + "\n  " + SE
sm = re.sub(re.escape(SS) + r".*?" + re.escape(SE), lambda m: block, sm, flags=re.S) if SS in sm else sm.replace("</urlset>", "  " + block + "\n</urlset>")
open(SM, "w", encoding="utf-8").write(sm)
# llms.txt NOTES 구간
LL, LS, LE = os.path.join(R, "llms.txt"), "<!-- [NOTES:AUTO] -->", "<!-- [/NOTES:AUTO] -->"
ll = open(LL, encoding="utf-8").read()
lb = LS + "\n## 수의사의 반려동물 노트 — 글 한 편씩 (%d편)\n" % len(made) + "\n".join("- [%s] %s: %snotes/%s.html" % (k, t, SITE, n) for n, t, _, k in made) + "\n" + LE
ll = re.sub(re.escape(LS) + r".*?" + re.escape(LE), lambda m: lb, ll, flags=re.S) if LS in ll else ll.rstrip() + "\n\n" + lb + "\n"
open(LL, "w", encoding="utf-8").write(ll)
print("노트 개별 쪽", len(made), "편 · sitemap·llms 갱신")
