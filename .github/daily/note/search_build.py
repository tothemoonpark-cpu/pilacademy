#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""search_build.py — 사이트 내 검색 기능을 만든다 (인덱스 생성 + 전 페이지 UI 삽입)

⭐ 2026-08-21 신설 — 작가님 지시

  *"성장연구소에 돋보기 표시, 그 옆에 검색어 입력할 수 있는 창. 검색어 입력하면
  그 검색어가 들어간 페이지 뜨게 하는 기능 넣자. (…) 직업인문학 검색창에 넣으면
  관련 내용 있는 글, 페이지 다 뜨게끔. 온토리, 펫로스 이런 거 치면 관련 글 뜨게끔."*

  ⛔ **왜 필요했나**: 작가님이 *"사실 내가 연구소에서 어떤 글이 어디 있는지 몰라서"*
  라고 하셨다. 페이지 21개 · 19만 자 · 칼럼 308편이 쌓였는데 **찾을 방법이 없었다.**
  방문자도 같은 처지다.

  *"연구소 어느 페이지에서도 그 검색 기능이 사용자 눈에 쉽게 띄이는 곳에 위치시켜."*

⭐ **자동 갱신이 핵심** — 작가님이 인덱스를 손으로 갱신할 일이 없어야 한다.
   `site_build.py` 가 매번 이 스크립트를 함께 실행한다(최상위 역할 원칙).

사용법:
    python3 search_build.py <저장소경로>            # 인덱스 생성 + UI 삽입
    python3 search_build.py <저장소경로> --check    # 어긋나 있으면 종료코드 1
"""
import os as _kst_os, time as _kst_time; _kst_os.environ['TZ'] = 'Asia/Seoul'; getattr(_kst_time,'tzset',lambda:None)()  # 한국 시간 고정 (2026-09-24 작가님 지시)
try:  # ⛔ 2026-08-31 — 「진행 중인 단계표가 없다」를 어떤 도구를 쓰든 눈앞에 띄운다
    import subprocess as _sp, os as _os
    _sp.run(["python3", _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "_표경보.py")])
except Exception:
    pass


import json
import re
import sys
from pathlib import Path

MARK_S = "<!-- [SEARCH:AUTO] 자동 생성 — 손으로 고치지 말 것 (도구/search_build.py) -->"
MARK_E = "<!-- [/SEARCH:AUTO] -->"

# ⛔ 색인·삽입 제외 — 2026-08-21 실측으로 발견
#    백업본·미리보기·테스트·검색엔진 인증 파일이 색인돼 「독저팅」 검색에
#    `index_원본백업_260627.html` 이 2위로 뜨는 사고가 있었다.
#    ⭐ 정본 판정 기준 = **sitemap.xml 에 있는 페이지만.**
SKIP = {"phillife.html", "vod.html"}          # 비활성화 확정 페이지
SKIP_PAT = ("_미리보기", "_백업", "_hero_", "test", "__",
            "google", "naver", "success")     # 백업·테스트·인증 파일


def live_pages(repo: Path):
    """sitemap.xml 에 등재된 페이지만 = 살아 있는 페이지. 없으면 패턴으로 거른다."""
    sm = repo / "sitemap.xml"
    names = set()
    if sm.exists():
        for m in re.finditer(r"<loc>([^<]+)</loc>", sm.read_text(encoding="utf-8", errors="ignore")):
            loc = m.group(1)
            n = loc.rstrip("/").split("/")[-1]
            # ⛔ 홈은 sitemap 에 파일명 없이 「…/pilacademy/」 로 적힌다 — 2026-08-21 누락 사고
            if loc.endswith("/") or not n.endswith(".html"):
                names.add("index.html")
            if n.endswith(".html"):
                names.add(n)
    out = []
    for f in sorted(repo.glob("*.html")):
        if f.name in SKIP:
            continue
        if names:
            if f.name not in names:
                continue
        elif any(k in f.name.lower() for k in SKIP_PAT):
            continue
        out.append(f)
    return out

# ── 검색 UI (헤더 삽입용) ────────────────────────────────────────────────
UI = MARK_S + """
<button class="site-search-btn" onclick="openSiteSearch()" aria-label="사이트 내 검색" title="검색">
  <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2"
       stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>
</button>
<div class="site-search-layer" id="siteSearchLayer" role="dialog" aria-modal="true" aria-label="사이트 내 검색">
  <div class="site-search-box">
    <div class="site-search-bar">
      <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2"
           stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.6-3.6"/></svg>
      <input type="search" id="siteSearchInput" placeholder="찾으시는 내용을 입력하세요 — 예: 진로독서, 펫로스, 직업인문학"
             autocomplete="off" aria-label="검색어">
      <button onclick="closeSiteSearch()" aria-label="닫기" class="site-search-close">&times;</button>
    </div>
    <div class="site-search-hint" id="siteSearchHint">
      <span>자주 찾는 것</span>
      <button onclick="quickSiteSearch('진로독서')">진로독서</button>
      <button onclick="quickSiteSearch('직업인문학')">직업인문학</button>
      <button onclick="quickSiteSearch('펫로스')">펫로스</button>
      <button onclick="quickSiteSearch('직무 문해력')">직무 문해력</button>
      <button onclick="quickSiteSearch('평생 현역')">평생 현역</button>
      <button onclick="quickSiteSearch('강연 문의')">강연 문의</button>
    </div>
    <div class="site-search-results" id="siteSearchResults"></div>
  </div>
</div>
""" + MARK_E

# ── CSS ────────────────────────────────────────────────────────────────
CSS = """
/* [SEARCH:AUTO] 사이트 내 검색 */
.site-search-btn{background:rgba(255,255,255,.16);border:0;color:#fff;width:38px;height:38px;border-radius:10px;
  display:inline-flex;align-items:center;justify-content:center;cursor:pointer;transition:background .18s;flex-shrink:0;margin-left:.9rem}
.site-search-btn:hover{background:rgba(255,255,255,.3)}
.site-search-layer{position:fixed;inset:0;background:rgba(22,24,29,.5);backdrop-filter:blur(3px);
  z-index:3000;display:none;padding:8vh 1rem 2rem}
.site-search-layer.on{display:block}
.site-search-box{max-width:720px;margin:0 auto;background:#fff;border-radius:16px;overflow:hidden;
  box-shadow:0 24px 60px rgba(0,0,0,.28)}
.site-search-bar{display:flex;align-items:center;gap:.7rem;padding:1rem 1.2rem;border-bottom:1px solid #ececec;color:#5b6066}
.site-search-bar input{flex:1;border:0;outline:0;font-size:1.02rem;font-family:inherit;color:#16181d;background:transparent}
.site-search-close{background:none;border:0;font-size:1.7rem;line-height:1;color:#9aa0a6;cursor:pointer;padding:0 .2rem}
.site-search-hint{display:flex;flex-wrap:wrap;gap:.45rem;align-items:center;padding:.85rem 1.2rem;border-bottom:1px solid #f2f2f2}
.site-search-hint span{font-size:0.79rem;color:#9aa0a6;margin-right:.2rem}
.site-search-hint button{background:#eef8f6;border:0;color:#1f9d93;font-size:0.85rem;font-weight:600;
  padding:.32rem .7rem;border-radius:999px;cursor:pointer;font-family:inherit}
.site-search-hint button:hover{background:#2bb7ac;color:#fff}
.site-search-results{max-height:56vh;overflow-y:auto;padding:.4rem 0}
.ssr-item{display:block;padding:.9rem 1.2rem;border-bottom:1px solid #f4f4f4;color:inherit}
.ssr-item:hover{background:#f7f9f9}
.ssr-item:last-child{border-bottom:0}
.ssr-t{font-weight:700;font-size:0.94rem;color:#16181d;margin-bottom:.2rem}
.ssr-k{font-size:0.72rem;color:#1f9d93;font-weight:600;margin-left:.4rem}
.ssr-s{font-size:0.85rem;color:#5b6066;line-height:1.55}
.ssr-s mark{background:#fff1a8;color:inherit;padding:0 .1em;border-radius:2px}
.ssr-empty{padding:2rem 1.2rem;text-align:center;color:#9aa0a6;font-size:0.94rem}
@media(max-width:768px){.site-search-layer{padding:4vh .7rem 1rem}.site-search-btn{margin-left:.4rem;width:34px;height:34px}}
/* [/SEARCH:AUTO] */
"""

# ── JS ─────────────────────────────────────────────────────────────────
JS = """
/* [SEARCH:AUTO] 사이트 내 검색 */
var __ssIndex=null,__ssLoading=false;
function openSiteSearch(){
  var l=document.getElementById('siteSearchLayer'); if(!l)return;
  l.classList.add('on'); document.body.style.overflow='hidden';
  var i=document.getElementById('siteSearchInput'); if(i){i.focus();}
  loadSiteIndex();
}
function closeSiteSearch(){
  var l=document.getElementById('siteSearchLayer'); if(!l)return;
  l.classList.remove('on'); document.body.style.overflow='';
}
function loadSiteIndex(){
  if(__ssIndex||__ssLoading)return; __ssLoading=true;
  fetch('search-index.json').then(function(r){return r.json();})
    .then(function(d){__ssIndex=d;__ssLoading=false;
      var q=document.getElementById('siteSearchInput'); if(q&&q.value.trim())runSiteSearch(q.value);})
    .catch(function(){__ssLoading=false;
      var b=document.getElementById('siteSearchResults');
      if(b)b.innerHTML='<div class="ssr-empty">검색 데이터를 불러오지 못했습니다.</div>';});
}
function quickSiteSearch(w){
  var i=document.getElementById('siteSearchInput'); if(i){i.value=w;i.focus();} runSiteSearch(w);
}
function __ssEsc(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function __ssSnippet(text,q){
  var lc=text.toLowerCase(),i=lc.indexOf(q.toLowerCase());
  if(i<0)return '';
  var s=Math.max(0,i-45),e=Math.min(text.length,i+q.length+95);
  var seg=(s>0?'…':'')+text.slice(s,e)+(e<text.length?'…':'');
  var re=new RegExp(q.replace(/[.*+?^${}()|[\\]\\\\]/g,'\\\\$&'),'gi');
  return __ssEsc(seg).replace(re,function(m){return '<mark>'+__ssEsc(m)+'</mark>';});
}
/* 2026-11-20 대표님 지시 — 「율하 강사」처럼 낱말을 띄어 쓰면, 그 낱말들이 서로 가까이(앞뒤 40자 안) 함께 있는 자리만 찾는다.
   한 페이지 안 서로 먼 곳에 따로 있는 것은 결과가 아니다. */
function __ssNear(lc,ws){
  var out=[],w0=ws[0],i=0,W=40;
  while((i=lc.indexOf(w0,i))>=0){
    var a=Math.max(0,i-W),b=Math.min(lc.length,i+w0.length+W),seg=lc.slice(a,b),ok=true;
    for(var k=1;k<ws.length;k++){ if(seg.indexOf(ws[k])<0){ok=false;break;} }
    if(ok)out.push(i);
    i+=w0.length;
  }
  return out;
}
function __ssMark(seg,ws){
  var lc=seg.toLowerCase(),m=[];
  ws.forEach(function(w){var i=0;while((i=lc.indexOf(w,i))>=0){m.push([i,i+w.length]);i+=w.length;}});
  m.sort(function(x,y){return x[0]-y[0];});
  var o='',p=0;
  m.forEach(function(r){ if(r[0]<p)return; o+=__ssEsc(seg.slice(p,r[0]))+'<mark>'+__ssEsc(seg.slice(r[0],r[1]))+'</mark>'; p=r[1]; });
  return o+__ssEsc(seg.slice(p));
}
function __ssSnip2(text,ws){
  var lc=text.toLowerCase(),pos=__ssNear(lc,ws);
  if(!pos.length)return '';
  var i=pos[0],s=Math.max(0,i-60),e=Math.min(text.length,i+ws[0].length+100);
  return (s>0?'…':'')+__ssMark(text.slice(s,e),ws)+(e<text.length?'…':'');
}
function runSiteSearch(q){
  var box=document.getElementById('siteSearchResults'); if(!box)return;
  q=(q||'').trim();
  if(q.length<2){box.innerHTML='';return;}
  if(!__ssIndex){box.innerHTML='<div class="ssr-empty">불러오는 중…</div>';loadSiteIndex();return;}
  var lq=q.toLowerCase(),out=[];
  var ws=lq.split(' ').filter(function(w){return w.length>0;});
  ws.sort(function(x,y){return y.length-x.length;});
  __ssIndex.forEach(function(d){
    var tl=d.t.toLowerCase(), hay=(d.t+' '+(d.d||'')).toLowerCase(), body=(d.x||'').toLowerCase();
    var n=__ssNear(hay,ws).length*3+__ssNear(body,ws).length;
    if(n>0){
      var sc=n + (tl.indexOf(lq)>=0?60:0) + (ws.every(function(w){return tl.indexOf(w)>=0;})?30:0) + (d.k==='페이지'?12:0);
      out.push({d:d,sc:sc});
    }
  });
  if(!out.length){
    box.innerHTML='<div class="ssr-empty">「'+__ssEsc(q)+'」에 대한 결과가 없습니다.</div>';return;}
  out.sort(function(a,b){return b.sc-a.sc;});
  box.innerHTML=out.slice(0,40).map(function(o){
    var d=o.d, sn=__ssSnip2(d.x||'',ws)||__ssSnip2(d.d||'',ws)||__ssEsc((d.d||'').slice(0,110));
    return '<a class="ssr-item" href="'+d.u+'"'+(d.k==='칼럼'?' target="_blank" rel="noopener"':'')+'>'
      +'<div class="ssr-t">'+__ssEsc(d.t)+'<span class="ssr-k">'+d.k+'</span></div>'
      +'<div class="ssr-s">'+sn+'</div></a>';
  }).join('');
}
document.addEventListener('DOMContentLoaded',function(){
  var i=document.getElementById('siteSearchInput');
  if(i){
    var tm=null;
    i.addEventListener('input',function(){clearTimeout(tm);var v=this.value;tm=setTimeout(function(){runSiteSearch(v);},140);});
  }
  var l=document.getElementById('siteSearchLayer');
  if(l)l.addEventListener('click',function(e){if(e.target===l)closeSiteSearch();});
  document.addEventListener('keydown',function(e){
    if(e.key==='Escape')closeSiteSearch();
    if((e.ctrlKey||e.metaKey)&&e.key==='k'){e.preventDefault();openSiteSearch();}
  });
});
/* [/SEARCH:AUTO] */
"""


def strip_html(html: str) -> str:
    """본문 텍스트만. script·style·noscript·주석·검색UI 제거.

    ⛔ 2026-08-21 버그: 검색 UI 자체의 텍스트(placeholder 「예: 진로독서, 펫로스…」와
       「자주 찾는 것」 버튼 6개)가 **모든 페이지 색인에 섞여** 들어갔다.
       그러면 「펫로스」를 쳐도 19개 페이지가 전부 뜬다. **반드시 먼저 걷어낸다.**
       (인덱스가 매 빌드마다 달라지는 순환도 이것 때문이었다)
    """
    t = re.sub(re.escape(MARK_S) + r".*?" + re.escape(MARK_E), " ", html, flags=re.S)
    t = re.sub(r"<!--.*?-->", " ", t, flags=re.S)
    # ⭐ 2026-11-20 — 이력 목록은 화면에서 스크립트로 그려져 색인에서 빠졌다(「율하아카데미」로 대표소개가 안 나옴).
    #    같은 내용을 담은 <noscript><div class="seo-static"> 사본은 지우지 않고 본문으로 남긴다. 칼럼 목록 사본은 칼럼이 따로 색인되므로 뺀다.
    def _keep(m):
        inner = m.group(1)
        return inner if ("seo-static" in inner and "칼럼 연재 이력" not in inner) else " "
    t = re.sub(r"<noscript[^>]*>(.*?)</noscript>", _keep, t, flags=re.S | re.I)
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", t, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    t = (t.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<")
          .replace("&gt;", ">").replace("&quot;", '"').replace("&#39;", "'"))
    return re.sub(r"\s+", " ", t).strip()


def build_index(repo: Path):
    items = []
    for f in live_pages(repo):
        html = f.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
        title = re.sub(r"\s*[|·-]\s*박근필성장연구소.*$", "", (m.group(1) if m else f.stem)).strip()
        dm = re.search(r'<meta name="description" content="(.*?)"', html, re.S | re.I)
        desc = (dm.group(1) if dm else "").strip()
        body = strip_html(html)
        # 헤더 메뉴는 모든 페이지에 같아서 검색 소음이 된다 — 앞부분 잘라낸다
        cut = body.find("공지사항")
        if 0 < cut < 400:
            body = body[cut + 4:]
        items.append({"u": f.name, "t": title, "d": desc, "x": body, "k": "페이지"})

    # 칼럼 308편 — author.html columnData 에서
    au = (repo / "author.html").read_text(encoding="utf-8", errors="ignore")
    seen = set()
    for mm in re.finditer(r'\{\s*url:"([^"]+)",\s*title:"((?:[^"\\]|\\.)*)"\s*\}', au):
        url, ttl = mm.group(1), mm.group(2).replace('\\"', '"')
        if url in seen:
            continue
        seen.add(url)
        items.append({"u": url, "t": ttl, "d": "", "x": ttl, "k": "칼럼"})
    # ⭐ 2026-09-29 반려동물 노트 개별 쪽(notes/) — 사이트 검색에서도 글 한 편으로 찾히게 (본문은 앞 600자만 — 색인 크기)
    for f in sorted((repo / "notes").glob("*.html")):
        html = f.read_text(encoding="utf-8", errors="ignore")
        m = re.search(r"<title>(.*?)</title>", html, re.S | re.I)
        title = re.sub(r"\s*\|\s*수의사의 반려동물 노트.*$", "", (m.group(1) if m else f.stem)).strip()
        dm = re.search(r'<meta name="description" content="(.*?)"', html, re.S | re.I)
        i, j = html.find('<main'), html.find('</main>')
        body = strip_html(html[i:j] if 0 <= i < j else html)[:600]
        items.append({"u": "notes/" + f.name, "t": title, "d": (dm.group(1) if dm else "").strip(), "x": body, "k": "노트"})
    return items


def inject(repo: Path) -> int:
    n = 0
    live = {f.name for f in live_pages(repo)}
    for f in sorted(repo.glob("*.html")):
        html = f.read_text(encoding="utf-8", errors="ignore")
        orig = html
        # 기존 블록 제거(멱등)
        # ⛔ 앞선 개행·들여쓰기까지 함께 걷어낸다 (2026-08-24 수리).
        #    블록만 지우면 그 자리에 **개행이 남고**, 삽입할 때 `\n` 을 새로 붙이므로
        #    실행마다 빈 줄이 늘어난다(실측: 한 번에 5줄씩 · index.html 462행 부근에 누적).
        #    빈 script 를 고친 뒤에도 md5 가 계속 바뀌던 원인이 이것이었다.
        # ⛔ UI 블록은 **끝 개행을 지우면 안 된다** (2026-08-24, 수리 중 내가 한 번 틀린 자리).
        #    _ins 가 `block + "\n" + pad + tag` 로 넣으므로, 뒤 `\n` 까지 지우면
        #    pad(공백)가 tag 앞에 그대로 눌어붙어 **`</nav>` 들여쓰기가 실행마다 8칸씩 늘어난다.**
        #    앞쪽만 걷어내는 것이 정답이다(끝은 MARK_E 에서 정확히 끊는다).
        html = re.sub(r"\n?[ \t]*" + re.escape(MARK_S) + r".*?" + re.escape(MARK_E), "", html, flags=re.S)
        # ⛔⛔ 순서가 생명이다 (2026-08-24 수리).
        #    전에는 「주석 구간 제거」가 「script 통째 제거」보다 **먼저** 있었다.
        #    그러면 주석 구간이 먼저 사라져 다음 줄의 패턴(`<script>` 뒤에 `/* [SEARCH:AUTO]`)이
        #    **더는 매치되지 않고 빈 `<script></script>` 껍데기만 남는다.**
        #    그 껍데기는 어느 패턴에도 안 걸리므로, 다음 실행에서 새 script 가 또 붙어
        #    **실행마다 1개씩 영구 누적**됐다(2026-08-24 실측: index.html 에 71개).
        #    → script 통째 제거를 **먼저** 한다.
        html = re.sub(r"\n?[ \t]*<script>\s*/\* \[SEARCH:AUTO\].*?\[/SEARCH:AUTO\] \*/\s*</script>", "", html, flags=re.S)
        # ⛔ CSS 블록은 **개행으로 시작해 개행으로 끝난다.** 앞만 걷어내면 뒤 개행이 남고,
        #    삽입 때 `\n` 이 또 붙어 **실행마다 빈 줄 2개**가 생겼다(2026-08-24 실측).
        #    → 앞뒤를 대칭으로 걷어내고, `\n*` 로 **이미 쌓인 빈 줄까지 한 번에 흡수**한다.
        # ⛔ CSS 만 앞을 `\n*` 로 둔다 — 세 블록의 사정이 다르다 (2026-08-24, 두 번 틀린 뒤 실험으로 확정).
        #    · UI  : `<!--…-->` 로 시작·끝 (개행 없음) → 앞 `\n?` 만. **뒤에 `\n?` 를 붙이면
        #             pad 가 tag 앞에 눌어붙어 `</nav>` 들여쓰기가 8칸씩 늘어난다.**
        #    · JS  : `\s*</script>` 가 끝 개행을 흡수한다 → 앞 `\n?` 만.
        #    · CSS : **개행으로 시작해 개행으로 끝난다** → 앞 `\n*`(누적분까지) + 뒤 `\n?`.
        #             앞을 `\n?` 로 두면 이미 쌓인 개행을 한 번에 하나씩만 걷어내고,
        #             삽입 때 CSS 자체의 앞 개행이 다시 붙어 **사이클마다 정확히 1자씩 순증**한다.
        html = re.sub(r"\n*[ \t]*/\* \[SEARCH:AUTO\].*?/\* \[/SEARCH:AUTO\] \*/\n?", "", html, flags=re.S)
        # ⛔ 이미 쌓인 빈 껍데기를 걷어낸다. 빈 script 는 어떤 기능도 하지 않으므로 지워도 무해하다.
        #    (이 한 줄이 없으면 과거에 쌓인 것이 영원히 남는다 — 순서만 고쳐서는 정리되지 않는다.)
        html = re.sub(r"\n?[ \t]*<script>\s*</script>", "", html)

        # ⛔ 살아 있는 페이지가 아니면 **제거만** 하고 넘어간다(백업본·테스트 파일)
        if f.name not in live:
            if html != orig:
                f.write_text(html, encoding="utf-8"); n += 1
            continue

        # ⛔ 2026-08-21 수리 — 닫는 태그의 **원래 들여쓰기를 그대로 되돌려 놓는다.**
        #    전에는 "\n    </style>" 처럼 들여쓰기를 임의로 4칸 붙였는데, 그러면
        #    columns_build 가 「생성한 것 ↔ 지금 파일」을 비교할 때 **삽입 블록을 지워도
        #    들여쓰기가 달라져** 영원히 「어긋남」으로 잡혔다(빌드가 매번 실패).
        #    삽입은 「끼워 넣기」여야 하며 **주변 한 글자도 바꾸면 안 된다.**
        def _ins(html, tag, block):
            m = re.search(r"([ \t]*)" + re.escape(tag), html)
            if not m:
                return html
            pad = m.group(1)
            return html[:m.start()] + block + "\n" + pad + tag + html[m.end():]

        # ① UI — </nav> 직전 (우측 상단)
        html = _ins(html, "</nav>", "        " + UI)
        # ② CSS — </style> 직전
        html = _ins(html, "</style>", CSS)
        # ③ JS — </body> 직전
        html = _ins(html, "</body>", "<script>" + JS + "</script>")

        if html != orig:
            f.write_text(html, encoding="utf-8")
            n += 1
    return n


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print("사용법: python3 search_build.py <저장소경로> [--check]")
        return 2
    repo = Path(args[0])
    if not repo.is_dir():
        print(f"❌ 폴더 없음: {repo}")
        return 2
    check = "--check" in sys.argv

    items = build_index(repo)
    pages = sum(1 for i in items if i["k"] == "페이지")
    cols = len(items) - pages
    idx = repo / "search-index.json"
    new = json.dumps(items, ensure_ascii=False, separators=(",", ":"))

    print("▶ 사이트 내 검색")
    print(f"   색인 대상: 페이지 {pages}개 + 칼럼 {cols}편 = {len(items)}건 · {len(new)//1024}KB")

    missing = [f.name for f in live_pages(repo)
               if f.name != 'index_blog-latest.html' and MARK_S not in f.read_text(encoding="utf-8", errors="ignore")]

    if check:
        bad = False
        if not idx.exists() or idx.read_text(encoding="utf-8") != new:
            print("   ❌ search-index.json 이 최신이 아닙니다"); bad = True
        if missing:
            print(f"   ❌ 검색창이 없는 페이지 {len(missing)}개: {', '.join(missing[:5])}"); bad = True
        if not bad:
            print("   ✅ 최신")
        return 1 if bad else 0

    idx.write_text(new, encoding="utf-8")
    n = inject(repo)
    print(f"   ✅ search-index.json 생성")
    print(f"   ✅ 검색창 삽입 — {n}개 페이지 (헤더 우측 상단)")
    print("   📌 단축키 Ctrl+K / ⌘K · Esc 로 닫기 · 바깥 클릭으로 닫기")
    return 0


if __name__ == "__main__":
    sys.exit(main())
