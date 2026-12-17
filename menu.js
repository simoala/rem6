/* Menu commun du site : à charger juste après <body> */
(() => {
  const FR = 'Français', AR = 'العربية';
  const M = [
    ['Cours', [[FR, 'cours_francais.html'], [AR, 'cours_arabe.html']]],
    ['QCM', [[FR, 'qcm_francais.html'], [AR, 'qcm_arabe.html']]],
    ['Examens blancs', [[FR, 'examens_arabe.html#fr-1'], [AR, 'examens_arabe.html#ar-1']]]
  ];
  const css = `.sm{position:relative;z-index:30;background:#1F2A44;color:#fff;direction:ltr;text-align:left;font:600 16px/1.3 "Segoe UI",system-ui,Roboto,Arial,sans-serif}
.sm *{box-sizing:border-box}.sm .in{max-width:1180px;margin:0 auto;min-height:60px;padding:0 16px;display:flex;align-items:center;gap:6px}
.sm a,.sm button{font:inherit;color:#fff;text-decoration:none;background:none;border:0;cursor:pointer}
.sm .br{display:flex;align-items:center;gap:10px;margin-right:auto;min-height:44px;font-size:17px}.sm .br i{font-style:normal;background:#FFE08A;color:#1F2A44;border-radius:8px;width:34px;height:34px;display:grid;place-items:center;font-weight:800;font-size:18px}
.sm nav{display:flex;align-items:center;gap:4px}.sm .gr{position:relative}.sm .t{display:flex;align-items:center;gap:7px;min-height:44px;padding:0 14px;border-radius:9px}.sm .t:hover,.sm .gr.op .t{background:#34436A}
.sm .t::after{content:"";width:7px;height:7px;border-right:2px solid;border-bottom:2px solid;transform:translateY(-2px) rotate(45deg)}.sm a.t::after{display:none}.sm .cur>.t,.sm .gr.cur.op>.t,.sm .gr.cur>.t:hover{background:#FFE08A;color:#1F2A44}
.sm .d{display:none;position:absolute;right:0;top:calc(100% + 6px);min-width:190px;background:#fff;border:1px solid #D5DBE6;border-radius:12px;padding:7px;box-shadow:0 10px 28px rgba(20,30,60,.22)}.sm .gr.op .d{display:block}
.sm .d a{display:flex;align-items:center;min-height:44px;padding:0 13px;border-radius:8px;color:#2459A6}.sm .d a[lang=ar]{color:#0E6B57;font:700 20px/1.3 AmiriW,AmiriQ,Amiri,"Traditional Arabic",serif}.sm .d a:hover{background:#EEF2F9}.sm .d a[aria-current]{background:#E8EFF9}.sm .d a[lang=ar][aria-current]{background:#E3F3EE}
.sm .bg{display:none;align-items:center;gap:9px;min-height:44px;padding:0 13px;border-radius:9px;background:#34436A}.sm a:focus-visible,.sm button:focus-visible{outline:3px solid #E0A800;outline-offset:2px}
@media(max-width:760px){.sm .in{flex-wrap:wrap;padding:8px 12px;min-height:60px}.sm .bg{display:flex}.sm nav{display:none;flex-basis:100%;flex-direction:column;align-items:stretch;gap:10px;padding:8px 0 10px}.sm.op nav{display:flex}
.sm .gr>button.t{pointer-events:none;background:none!important;color:#C9D4EC!important;min-height:30px;padding:0 2px;font-size:15px}.sm .gr>button.t::after{display:none}.sm a.t{background:#34436A;justify-content:center}.sm .cur>a.t{background:#FFE08A}
.sm .d,.sm .gr.op .d{display:grid;grid-template-columns:1fr 1fr;gap:8px;position:static;min-width:0;background:none;border:0;padding:0;box-shadow:none}.sm .d a{background:#fff;justify-content:center}.sm .d a[aria-current]{box-shadow:inset 0 0 0 3px #FFE08A}}
@media print{.sm{display:none}}`;
  const page = location.pathname.split('/').pop() || 'index.html';
  const here = u => { const [p, h] = u.split('#'); return p === page && (!h || h.slice(0, 2) === (document.documentElement.lang || 'fr').slice(0, 2)); };
  const link = ([t, u]) => `<a href="${u}" data-u="${u}" lang="${t === AR ? 'ar' : 'fr'}"${t === AR ? ' dir="rtl"' : ''}>${t}</a>`;
  const html = `<style>${css}</style><div class="sm" lang="fr"><div class="in"><a class="br" href="index.html"><i aria-hidden="true">D</i>Didactique</a><button class="bg" type="button" aria-expanded="false" aria-controls="smn">☰ Menu</button><nav id="smn" aria-label="Menu du site"><div class="gr${page === 'index.html' ? ' cur' : ''}"><a class="t" href="index.html"${page === 'index.html' ? ' aria-current="page"' : ''}>Accueil</a></div>${M.map(([t, l]) => `<div class="gr${l.some(x => x[1].split('#')[0] === page) ? ' cur' : ''}"><button class="t" type="button" aria-expanded="false">${t}</button><div class="d">${l.map(link).join('')}</div></div>`).join('')}</nav></div></div>`;
  document.body.insertAdjacentHTML('afterbegin', html);
  const sm = document.querySelector('.sm'), G = [...sm.querySelectorAll('.gr')], bg = sm.querySelector('.bg');
  const shut = k => G.forEach(g => { if (g !== k) { g.classList.remove('op'); g.querySelector('button')?.setAttribute('aria-expanded', 'false'); } });
  G.forEach(g => { const b = g.querySelector('button'); if (b) b.onclick = () => { shut(g); b.setAttribute('aria-expanded', g.classList.toggle('op')); }; });
  const burger = v => { sm.classList.toggle('op', v); bg.setAttribute('aria-expanded', v); bg.textContent = v ? '✕ Fermer' : '☰ Menu'; };
  bg.onclick = () => burger(!sm.classList.contains('op'));
  sm.addEventListener('click', e => { if (e.target.closest('.d a')) { shut(); burger(false); } });
  document.addEventListener('click', e => { if (!sm.contains(e.target)) shut(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { const o = sm.querySelector('.gr.op button'); shut(); if (o) o.focus(); else if (sm.classList.contains('op')) { burger(false); bg.focus(); } } });
  window.majMenu = () => sm.querySelectorAll('.d a').forEach(a => here(a.dataset.u) ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  majMenu();
})();
