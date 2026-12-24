# -*- coding: utf-8 -*-
"""노트_하루추가_적용.py <pilacademy> <노트_YYMMDD.json> — 꾸러미의 날짜 칸·구조화 데이터·카드 그림을 vet-notes.html 에 더하고 개별 쪽·sitemap·llms·검색색인을 새로 만든다(2026-12-24 신설, 클라우드 저장소에서 실행). 이미 있는 글(id)은 건너뛴다."""
import sys, re, json, base64, os, subprocess
R, J = sys.argv[1], json.load(open(sys.argv[2], encoding='utf-8')); H = os.path.dirname(os.path.abspath(__file__)); p = os.path.join(R, 'vet-notes.html'); h = open(p, encoding='utf-8').read(); add = []
for d in sorted(J['days']):
    b = J['days'][d]; arts = [a for a in re.findall(r'<article class="note".*?</article>', b, re.S) if re.search(r'id="([^"]+)"', a).group(1) not in set(re.findall(r'<article class="note" id="([^"]+)"', h))]
    if not arts: continue
    ids = [re.search(r'id="([^"]+)"', a).group(1) for a in arts]; m = re.search(r'<details class="day" id="d%s">.*?</details>' % d, h, re.S)
    if m:
        o = m.group(0); assert o.endswith('</div></details>'); n = o[:-len('</div></details>')] + ''.join(arts) + '</div></details>'
        k = len(re.findall(r'<p class="kind">긴 글</p>', n)); base = re.search(r'글 \d+편', o); n = re.sub(r'(<span class="day-meta">)[^<]*', lambda x: x.group(1) + (base.group(0) if base else '') + (f' · 긴 글 {k}' if k and base else f'긴 글 {k}' if k else ''), n, count=1)
        h = h.replace(o, n)
    else:
        later = [x for x in re.findall(r'<details class="day" id="d(\d{6})">', h) if x < d]; at = h.index(f'<details class="day" id="d{later[0]}">'); h = h[:at] + b + '\n' + h[at:]
        lab = re.search(r'day-date">(.*?)<', b).group(1); t = f'<a href="#d{later[0]}">'; h = h.replace(t, f'<a href="#d{d}">{lab}</a> ' + t, 1)
    add += ids
if not add: print('더할 글 없음'); sys.exit()
m = re.search(r'<script type="application/ld\+json">(\{"@context": "https://schema.org", "@type": "Blog".*?)</script>', h, re.S); L = json.loads(m.group(1)); have = {x['url'] for x in L['blogPost']}
new = [x for x in J['ld'] if x['url'] not in have]; L['blogPost'] = sorted(new + L['blogPost'], key=lambda x: x['datePublished'], reverse=True); h = h.replace(m.group(1), json.dumps(L, ensure_ascii=False))
h = h.replace("펫로스 증후군·펫로스 신드롬", "펫로스 증후군(펫로스 신드롬)")
assert h.count('<article class="note"') == h.count('</article>'); open(p, 'w', encoding='utf-8').write(h)
for k, v in J['img'].items(): open(os.path.join(R, 'notes', k), 'wb').write(base64.b64decode(v))
s = os.path.join(R, 'sitemap.xml'); t = open(s, encoding='utf-8').read(); open(s, 'w', encoding='utf-8').write(re.sub(r'(<loc>[^<]*/vet-notes\.html</loc>\s*<lastmod>)[^<]*', r'\g<1>' + max(x['datePublished'] for x in L['blogPost']), t))
for q in ('note_pages_build.py', 'petloss_stories_build.py', 'search_build.py'):
    r = subprocess.run([sys.executable, os.path.join(H, q), R], capture_output=True, text=True); print(q, r.returncode, (r.stdout + r.stderr).strip()[-300:])
print('더함', add)
