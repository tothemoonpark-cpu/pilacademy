/* cards.js — 글이 긴 카드를 요약만 보여 주고, 누르면 같은 화면 안에서 상세 창으로 여는 장치 (2026-12-02)
   · 상세 글은 HTML에 그대로 남는다(검색 엔진·AI가 읽는 내용 불변). 화면에서만 줄여 보인다.
   · 스크립트가 꺼져 있거나 <dialog>를 못 쓰는 브라우저면 전부 펼쳐진 채로 보인다.
   · 쓰는 법: 페이지에 <script src="cards.js" defer></script> 한 줄.
     대상 = 아래 SEL 목록의 카드. 카드에 data-cards="off" 를 주면 제외한다. */
(function () {
  if (window.__pilCards) return; window.__pilCards = 1;
  if (typeof HTMLDialogElement === 'undefined') return;
  var SEL = '.rv-grid>.rv-card,.proof-grid>.proof-card,.topic-grid>.topic-card,.again-grid>.again-card,.why-grid>.why-card,.host-grid>.host-card,.give-grid>.give-card,.notices>.notice';
  var LINES = 3, LI_SHOW = 3;
  var css = '.pc-card{cursor:pointer;position:relative;transition:box-shadow .15s,transform .15s}' +
    '.pc-card:hover,.pc-card:focus-visible{box-shadow:0 6px 22px rgba(31,92,77,.14);transform:translateY(-2px);outline:none}' +
    '.pc-card:focus-visible{outline:2px solid #2f7d68;outline-offset:2px}' +
    '.pc-card p,.pc-card .dsc,.pc-card>span:not(.lab):not(.tag):not(.pc-more),.pc-card .note{display:-webkit-box;-webkit-box-orient:vertical;-webkit-line-clamp:' + LINES + ';overflow:hidden}' +
    '.pc-card li.pc-li-hide{display:none}' +
    '.pc-more{display:inline-flex;align-items:center;gap:4px;margin-top:.7rem;font-size:.88rem;font-weight:700;color:#1f5c4d;background:#eef8f6;border-radius:999px;padding:.3rem .8rem}' +
    '.pc-more:after{content:"›";font-size:1.1em}' +
    '.pc-dlg{margin:auto!important;position:fixed;inset:0;border:0;border-radius:18px;padding:0;width:min(680px,92vw);max-height:86vh;box-shadow:0 20px 60px rgba(0,0,0,.28);color:#16181d;background:#fff}' +
    '.pc-dlg::backdrop{background:rgba(20,28,26,.55)}' +
    '.pc-dlg-in{padding:1.8rem 1.8rem 1.6rem;overflow:auto;max-height:86vh;box-sizing:border-box}' +
    '.pc-dlg-in>*{margin:0!important;break-inside:auto!important;box-shadow:none!important;transform:none!important;width:auto!important;max-width:none!important;border:0!important;padding:0!important;background:none!important}' +
    '.pc-dlg-in p,.pc-dlg-in .dsc,.pc-dlg-in>*>span:not(.lab):not(.tag),.pc-dlg-in .note{display:block!important;-webkit-line-clamp:unset!important;overflow:visible!important;font-size:1rem!important;line-height:1.85!important}' +
    '.pc-dlg-in .lab,.pc-dlg-in .tag{display:inline-block!important;font-size:.82rem!important;line-height:1.4!important;padding:.2rem .62rem!important;background:#eef8f6!important;color:#1f5c4d;border-radius:14px;margin-bottom:.8rem!important}.pc-dlg-in .ttl,.pc-dlg-in h3{font-size:1.12rem;line-height:1.5}' +
    '.pc-dlg-in li.pc-li-hide{display:list-item!important}' +
    '.pc-more{display:none}.pc-dlg-in .pc-more{display:none!important}' +
    '.pc-card .pc-more{display:inline-flex}' +
    '.pc-x{position:sticky;top:0;float:right;margin:0 0 .4rem .6rem;appearance:none;border:0;background:#eef8f6;color:#1f5c4d;font:inherit;font-weight:800;font-size:1.3rem;line-height:1;width:40px;height:40px;border-radius:50%;cursor:pointer}' +
    '.pc-x:hover,.pc-x:focus-visible{background:#d9efe7;outline:2px solid #2f7d68}' +
    '@media(max-width:640px){.pc-dlg-in{padding:1.3rem 1.2rem}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var dlg = document.createElement('dialog'); dlg.className = 'pc-dlg'; dlg.setAttribute('aria-label', '상세 내용');
  var inner = document.createElement('div'); inner.className = 'pc-dlg-in'; dlg.appendChild(inner);
  document.body.appendChild(dlg);
  var lastFocus = null;
  function close() { if (dlg.open) dlg.close(); }
  dlg.addEventListener('click', function (e) { if (e.target === dlg) close(); });
  dlg.addEventListener('close', function () { inner.innerHTML = ''; if (lastFocus && lastFocus.focus) lastFocus.focus(); });

  function open(card) {
    lastFocus = card; inner.innerHTML = '';
    var x = document.createElement('button'); x.type = 'button'; x.className = 'pc-x'; x.setAttribute('aria-label', '닫기'); x.textContent = '×';
    x.addEventListener('click', close); inner.appendChild(x);
    var c = card.cloneNode(true);
    c.classList.remove('pc-card'); c.removeAttribute('tabindex'); c.removeAttribute('role'); c.removeAttribute('aria-haspopup');
    [].forEach.call(c.querySelectorAll('[id]'), function (n) { n.removeAttribute('id'); });
    [].forEach.call(c.querySelectorAll('.pc-more'), function (n) { n.remove(); });
    inner.appendChild(c); dlg.showModal(); inner.scrollTop = 0; x.focus();
  }

  function overflowed(card) {
    var els = card.querySelectorAll('p,.dsc,.note,:scope>span'), i;
    for (i = 0; i < els.length; i++) if (els[i].scrollHeight > els[i].clientHeight + 1) return true;
    var lis = card.querySelectorAll('li'); return lis.length > LI_SHOW;
  }

  function enhance(card) {
    if (card.dataset.cards === 'off' || card.classList.contains('pc-card')) return;
    card.classList.add('pc-card');
    var lis = card.querySelectorAll('li');
    [].forEach.call(lis, function (li, i) { if (i >= LI_SHOW) li.classList.add('pc-li-hide'); });
    if (!overflowed(card)) { // 짧은 카드는 그대로 둔다
      card.classList.remove('pc-card'); [].forEach.call(lis, function (li) { li.classList.remove('pc-li-hide'); }); return;
    }
    card.setAttribute('tabindex', '0'); card.setAttribute('role', 'button'); card.setAttribute('aria-haspopup', 'dialog');
    var m = document.createElement('span'); m.className = 'pc-more'; m.textContent = '자세히 보기'; card.appendChild(m);
    card.addEventListener('click', function (e) { if (e.target.closest('a')) return; open(card); });
    card.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); open(card); } });
  }

  function run() { [].forEach.call(document.querySelectorAll(SEL), enhance); }
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(run); else window.addEventListener('load', run);
  window.addEventListener('load', run);
})();
