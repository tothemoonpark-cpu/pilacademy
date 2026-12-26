# 매일 자동 갱신: 팟캐스트 목록(podcast.html)과 블로그 최신 글(index_blog-latest.html). 팟캐스트는 podcast_plan.json 의 날짜 21시(한국)가 지나고 실제로 공개된 편만 넣는다.
import re, html, json, datetime, urllib.request, urllib.parse
now = datetime.datetime.utcnow() + datetime.timedelta(hours=9)
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=40).read().decode('utf-8')
p = open('podcast.html', encoding='utf-8').read(); n = 0
for e in sorted(json.load(open('.github/daily/podcast_plan.json', encoding='utf-8')), key=lambda x: x['date']):
    if e['id'] in p or now < datetime.datetime.fromisoformat(e['date'] + 'T21:00'): continue
    try: get('https://www.youtube.com/oembed?format=json&url=' + urllib.parse.quote('https://youtu.be/' + e['id'], safe=''))
    except Exception as x: print('아직 공개 전', e['date'], x); continue
    _, m, d = e['date'].split('-')
    li = f'''                <li class="pod-ep"><a href="https://youtu.be/{e['id']}" target="_blank" rel="noopener"><span class="pod-date">{int(m)}월 {int(d)}일 {e['day']}요일</span><span class="pod-title">{html.escape(e['title'])}</span><span class="pod-go">유튜브에서 듣기 →</span></a></li>\n'''
    p = p.replace('<!--POD:LIST-->\n', '<!--POD:LIST-->\n' + li, 1); n += 1; print('추가', e['date'])
if n:
    p = re.sub(r'(<span id="pod-count">)\d+', lambda m: m.group(1) + str(p.count('<li class="pod-ep">')), p); open('podcast.html', 'w', encoding='utf-8').write(p)
try:
    I = []
    for it in re.findall(r'<item>(.*?)</item>', get('https://rss.blog.naver.com/tothemoon_park.xml'), re.S):
        t = re.search(r'<title><!\[CDATA\[(.*?)\]\]></title>', it, re.S); g = re.search(r'<guid>(.*?)</guid>', it)
        if t and g: I.append((t.group(1).strip(), g.group(1).strip()))
    assert len(I) >= 10, len(I)
    f = 'index_blog-latest.html'; s = open(f, encoding='utf-8').read(); i = s.index('<ul>') + 5; j = s.index('  </ul>')
    new = s[:i] + '\n'.join(f'      <li><a href="{html.escape(u)}">{html.escape(t)}</a></li>' for t, u in I) + '\n' + s[j:]
    if new != s: open(f, 'w', encoding='utf-8').write(re.sub(r'업데이트: \d{4}-\d\d-\d\d', '업데이트: ' + now.strftime('%Y-%m-%d'), new)); print('블로그 목록 갱신', len(I))
except Exception as x: print('블로그 목록은 건너뜀', x)
try:  # 261226 글자 형식 사이트맵: 구글 서치콘솔이 sitemap.xml 을 계속 못 가져가 같은 주소를 sitemap.txt 로도 낸다
    U = re.findall(r'<loc>([^<]+)</loc>', open('sitemap.xml', encoding='utf-8').read()); assert len(U) > 100
    open('sitemap.txt', 'w', encoding='utf-8').write('\n'.join(U) + '\n')
except Exception as x: print('sitemap.txt 건너뜀', x)
