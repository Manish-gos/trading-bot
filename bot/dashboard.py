"""Builds reports/dashboard.html: a single self-contained page (no internet needed
to view it) with market regime, swing picks + charts, intraday signals,
track record, strategy explanation and the intraday/API guide."""
from __future__ import annotations

import json
from datetime import datetime

import config as C
from .network import ROOT

REPORTS = ROOT / "reports"
OUT = REPORTS / "dashboard.html"


def _load(name: str):
    p = REPORTS / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def build() -> str:
    from . import history
    rows = history.load()
    payload = {
        "generated": datetime.now().strftime("%d %b %Y, %I:%M %p"),
        "swing": _load("swing_latest.json"),
        "intraday": _load("intraday_latest.json"),
        "history": sorted(rows, key=lambda r: (r["date"], -r.get("score", 0)), reverse=True),
        "stats": history.stats(rows),
        "config": {k: getattr(C, k) for k in dir(C) if k.isupper()},
    }
    blob = json.dumps(payload, separators=(",", ":")).replace("</", "<\\/")
    OUT.write_text(TEMPLATE.replace("__DATA__", blob), encoding="utf-8")
    return str(OUT)


TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>NSE Trading Desk</title>
<style>
:root{--bg:#f5f6f8;--card:#fff;--ink:#18202b;--mute:#667085;--line:#e4e7ec;--acc:#2f5bea;
--up:#14804a;--dn:#c8322f;--warn:#b54708;--upbg:#e7f6ee;--dnbg:#fdecec;--warnbg:#fff4e5;--accbg:#eaf0ff}
@media (prefers-color-scheme:dark){:root{--bg:#0f1318;--card:#171c23;--ink:#e6e9ee;--mute:#98a2b3;
--line:#2a313b;--acc:#7c9bff;--up:#3ccf86;--dn:#ff6b67;--warn:#f5a524;--upbg:#12301f;--dnbg:#3a1716;
--warnbg:#3a2a0e;--accbg:#1c2648}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);
font:14px/1.5 "Segoe UI",system-ui,-apple-system,Roboto,Arial,sans-serif}
header{background:var(--card);border-bottom:1px solid var(--line);padding:14px 24px;display:flex;
align-items:center;gap:16px;flex-wrap:wrap;position:sticky;top:0;z-index:5}
header h1{font-size:18px;margin:0}header .gen{color:var(--mute);font-size:12px;margin-left:auto}
nav{display:flex;gap:4px;flex-wrap:wrap}nav button{border:0;background:none;color:var(--mute);
padding:7px 12px;border-radius:8px;cursor:pointer;font:inherit;font-weight:600}
nav button.on{background:var(--accbg);color:var(--acc)}
main{max-width:1240px;margin:0 auto;padding:20px 16px 60px}section{display:none}section.on{display:block}
.grid{display:grid;gap:14px;grid-template-columns:repeat(auto-fit,minmax(190px,1fr))}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}
.k{color:var(--mute);font-size:12px;text-transform:uppercase;letter-spacing:.04em}
.v{font-size:24px;font-weight:700;margin-top:2px;font-variant-numeric:tabular-nums}
.pill{display:inline-block;padding:2px 9px;border-radius:99px;font-size:12px;font-weight:700}
.BULLISH,.LONG,.Target-hit{background:var(--upbg);color:var(--up)}
.BEARISH,.SHORT,.Stop-hit{background:var(--dnbg);color:var(--dn)}
.NEUTRAL,.UNKNOWN,.Time-exit,.Squared-off,.Pending{background:var(--warnbg);color:var(--warn)}
.Open,.Breakout,.Pullback{background:var(--accbg);color:var(--acc)}.Not-triggered{background:var(--line);color:var(--mute)}
h2{font-size:17px;margin:26px 0 10px}h3{font-size:15px;margin:18px 0 6px}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}
th,td{padding:9px 10px;border-bottom:1px solid var(--line);text-align:left;white-space:nowrap}
th{font-size:12px;color:var(--mute);font-weight:600;text-transform:uppercase;letter-spacing:.03em}
tbody tr{cursor:pointer}tbody tr:hover{background:var(--accbg)}
.tw{overflow-x:auto;background:var(--card);border:1px solid var(--line);border-radius:12px}
.up{color:var(--up)}.dn{color:var(--dn)}.mute{color:var(--mute)}
.detail{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:16px;margin-top:14px}
@media(max-width:820px){.detail{grid-template-columns:1fr}}
.chart svg{width:100%;height:auto;display:block}.legend{font-size:12px;color:var(--mute);margin-top:6px}
.legend i{display:inline-block;width:12px;height:3px;vertical-align:middle;margin:0 4px 0 10px}
ul.why{margin:6px 0 0;padding-left:18px}ul.why li{margin:3px 0}
.lv{display:grid;grid-template-columns:auto 1fr;gap:4px 14px;margin-top:10px}
.lv b{font-variant-numeric:tabular-nums}
.note{background:var(--warnbg);color:var(--ink);border-left:4px solid var(--warn);padding:10px 14px;
border-radius:8px;margin:14px 0;font-size:13px}
.doc p,.doc li{max-width:900px}.doc td,.doc th{white-space:normal;vertical-align:top}
.doc table{background:var(--card);border:1px solid var(--line);border-radius:12px;overflow:hidden}
code{background:var(--accbg);padding:1px 5px;border-radius:4px;font-size:12.5px}
.empty{padding:30px;text-align:center;color:var(--mute)}
</style></head><body>
<header><h1>NSE Trading Desk</h1>
<nav id="nav"></nav><span class="gen" id="gen"></span></header>
<main>
<section id="overview"></section>
<section id="swing"></section>
<section id="intraday"></section>
<section id="record"></section>
<section id="strategy" class="doc"></section>
<section id="guide" class="doc"></section>
</main>
<script>
const D = __DATA__;
const $ = s => document.querySelector(s);
const f = (n, d=2) => n==null ? '–' : Number(n).toLocaleString('en-IN',{minimumFractionDigits:d,maximumFractionDigits:d});
const cls = s => String(s).replace(/ /g,'-');
const pill = s => `<span class="pill ${cls(s)}">${s}</span>`;
const pct = n => n==null ? '–' : `<span class="${n>=0?'up':'dn'}">${n>=0?'+':''}${f(n)}%</span>`;
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();

/* ---------------- tabs ---------------- */
const TABS = [['overview','Overview'],['swing','Swing picks'],['intraday','Intraday'],
  ['record','Track record'],['strategy','How it works'],['guide','Intraday & APIs']];
$('#nav').innerHTML = TABS.map(([id,t])=>`<button data-t="${id}">${t}</button>`).join('');
function show(id){document.querySelectorAll('section').forEach(s=>s.classList.toggle('on',s.id===id));
  document.querySelectorAll('nav button').forEach(b=>b.classList.toggle('on',b.dataset.t===id));
  try{localStorage.setItem('tab',id)}catch(e){}}
$('#nav').onclick = e => e.target.dataset.t && show(e.target.dataset.t);
$('#gen').textContent = 'Updated ' + D.generated;

/* ---------------- charts (plain SVG) ---------------- */
function chart(c, opt={}){
  const W=760,H=320,VH=60,P={l:8,r:58,t:10,b:22}, n=c.c.length;
  if(!n) return '<div class="empty">No chart data</div>';
  const lines = opt.lines||[], levels = opt.levels||[];
  let lo=Math.min(...(c.l||c.c)), hi=Math.max(...(c.h||c.c));
  lines.forEach(L=>L.data.forEach(v=>{if(v!=null){lo=Math.min(lo,v);hi=Math.max(hi,v)}}));
  levels.forEach(L=>{lo=Math.min(lo,L.v);hi=Math.max(hi,L.v)});
  const pad=(hi-lo)*.05; lo-=pad; hi+=pad;
  const ph=H-P.t-P.b-(c.v?VH:0), cw=(W-P.l-P.r)/n;
  const x=i=>P.l+cw*i+cw/2, y=v=>P.t+(hi-v)/(hi-lo)*ph;
  const up=css('--up'), dn=css('--dn'), mute=css('--mute'), line=css('--line');
  let s=`<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${opt.label||'price chart'}">`;
  for(let k=0;k<=4;k++){const v=lo+(hi-lo)*k/4;
    s+=`<line x1="${P.l}" x2="${W-P.r}" y1="${y(v)}" y2="${y(v)}" stroke="${line}"/>`+
       `<text x="${W-P.r+4}" y="${y(v)+4}" font-size="11" fill="${mute}">${f(v,v>1000?0:1)}</text>`}
  if(c.v){const mv=Math.max(...c.v)||1, base=H-P.b;
    c.v.forEach((v,i)=>{const h=v/mv*(VH-8), u=c.c[i]>=(c.o?c.o[i]:c.c[i-1]||c.c[i]);
      s+=`<rect x="${x(i)-cw*.35}" y="${base-h}" width="${cw*.7}" height="${h}" fill="${u?up:dn}" opacity=".35"/>`})}
  if(c.o){c.c.forEach((cl,i)=>{const o=c.o[i],u=cl>=o,col=u?up:dn;
    s+=`<line x1="${x(i)}" x2="${x(i)}" y1="${y(c.h[i])}" y2="${y(c.l[i])}" stroke="${col}"/>`+
       `<rect x="${x(i)-cw*.33}" y="${y(Math.max(o,cl))}" width="${Math.max(1,cw*.66)}" height="${Math.max(1,Math.abs(y(o)-y(cl)))}" fill="${col}"/>`})}
  lines.forEach(L=>{const pts=L.data.map((v,i)=>v==null?null:`${x(i)},${y(v)}`).filter(Boolean).join(' ');
    s+=`<polyline points="${pts}" fill="none" stroke="${L.color}" stroke-width="${L.w||1.6}"/>`});
  levels.forEach(L=>{s+=`<line x1="${P.l}" x2="${W-P.r}" y1="${y(L.v)}" y2="${y(L.v)}" stroke="${L.color}" stroke-dasharray="5 4"/>`+
    `<rect x="${W-P.r}" y="${y(L.v)-8}" width="${P.r}" height="16" fill="${L.color}"/>`+
    `<text x="${W-P.r+4}" y="${y(L.v)+4}" font-size="11" fill="#fff" font-weight="700">${f(L.v,L.v>1000?0:1)}</text>`});
  const step=Math.max(1,Math.round(n/6));
  for(let i=Math.floor(step/2);i<n;i+=step) s+=`<text x="${x(i)}" y="${H-6}" font-size="11" fill="${mute}" text-anchor="middle">${c.d[i].length>5?c.d[i].slice(5):c.d[i]}</text>`;
  return s+'</svg>'+(opt.legend?`<div class="legend">${opt.legend}</div>`:'');
}
const lg = (c,t)=>`<i style="background:${c}"></i>${t}`;

/* ---------------- overview ---------------- */
(function(){
  const S=D.swing, st=D.stats, r=S?S.regime:null;
  if(!S){$('#overview').innerHTML='<div class="empty card">No scan yet. Run <code>python main.py</code>.</div>';return}
  const top=S.picks.slice(0,3).map(p=>`<b>${p.symbol}</b> (${p.setup}, ${p.score})`).join(' · ')||'none';
  $('#overview').innerHTML = `
  <div class="grid">
   <div class="card"><div class="k">Market regime</div><div class="v">${pill(r.label)}</div><div class="mute">${r.detail}</div></div>
   <div class="card"><div class="k">Nifty 50</div><div class="v">${f(r.nifty)}</div><div>${pct(r.chg_1d_pct)} on ${r.as_of}</div></div>
   <div class="card"><div class="k">Swing setups</div><div class="v">${S.picks.length}</div><div class="mute">${S.candidates} qualified of ${S.scanned} scanned</div></div>
   <div class="card"><div class="k">Intraday signals</div><div class="v">${D.intraday?D.intraday.signals.length:'–'}</div><div class="mute">${D.intraday?('session '+D.intraday.session+', '+D.intraday.source):'not run'}</div></div>
   <div class="card"><div class="k">Track record (closed)</div><div class="v">${st.win_rate==null?'–':st.win_rate+'%'}</div><div class="mute">win rate · ${st.closed} closed · avg ${st.avg_pnl==null?'–':f(st.avg_pnl)+'%'}</div></div>
  </div>
  ${r.label!=='BULLISH'?`<div class="note"><b>Caution:</b> ${r.detail}</div>`:''}
  <h2>Top ideas for the next session (data as of ${S.as_of})</h2><div class="card">${top}
   <div class="mute" style="margin-top:6px">Open the <a href="#" onclick="show('swing');return false">Swing picks</a> tab for levels, charts and reasons.</div></div>
  <h2>Nifty 50 – last 12 months</h2><div class="card chart"></div>
  <div class="note">Research tool, not investment advice. Signals are mechanical; check the chart, news and results calendar before acting.</div>`;
  const c=r.chart; if(c.c) $('#overview .chart').innerHTML = chart({d:c.d,c:c.c,l:c.c,h:c.c},{label:'Nifty 50',
    lines:[{data:c.c,color:css('--ink'),w:1.8},{data:c.e50,color:css('--acc')},{data:c.e200,color:css('--warn')}],
    legend:lg(css('--ink'),'Nifty close')+lg(css('--acc'),'50 EMA')+lg(css('--warn'),'200 EMA')});
})();

/* ---------------- swing ---------------- */
function swingDetail(p){
  const c=p.chart;
  return `<div class="detail"><div class="card chart"><b>${p.symbol}</b> – last ${c.c.length} sessions
   ${chart(c,{label:p.symbol,lines:[{data:c.e20,color:css('--acc')},{data:c.e50,color:css('--warn')}],
     levels:[{v:p.target,color:css('--up')},{v:p.entry,color:css('--acc')},{v:p.stop,color:css('--dn')}],
     legend:lg(css('--acc'),'20 EMA')+lg(css('--warn'),'50 EMA')+lg(css('--up'),'target')+lg(css('--dn'),'stop')})}</div>
   <div class="card"><div>${pill(p.setup)} score <b>${p.score}</b>/100</div>
    <div class="lv"><span class="mute">Buy above</span><b>₹${f(p.trigger)}</b>
     <span class="mute">Ref. entry (close)</span><b>₹${f(p.entry)}</b>
     <span class="mute">Stop-loss</span><b class="dn">₹${f(p.stop)} (−${f(p.risk_pct)}%)</b>
     <span class="mute">Target (${D.config.REWARD_RISK}R)</span><b class="up">₹${f(p.target)} (+${f(p.reward_pct)}%)</b>
     <span class="mute">Quantity</span><b>${p.qty} sh · ₹${f(p.capital_needed,0)}</b>
     <span class="mute">Max loss</span><b>₹${f(p.qty*(p.entry-p.stop),0)}</b>
     <span class="mute">RSI · Volume</span><b>${p.rsi} · ${p.vol_x}x</b>
     <span class="mute">3M return · vs Nifty</span><b>${pct(p.ret_3m_pct)} · ${pct(p.rs_vs_nifty_pct)}</b></div>
    <h3>Why it was picked</h3><ul class="why">${p.reasons.map(r=>`<li>${r}</li>`).join('')}</ul>
    <h3>Plan</h3><ul class="why"><li>Enter only if price trades above ₹${f(p.trigger)} next session.</li>
     <li>Place stop at ₹${f(p.stop)} immediately.</li><li>Book at ₹${f(p.target)} or trail stop below the 20 EMA.</li>
     <li>Exit after ${D.config.MAX_HOLD_DAYS} sessions if neither is hit.</li></ul></div></div>`;
}
(function(){
  const S=D.swing; if(!S){$('#swing').innerHTML='<div class="empty card">No scan yet.</div>';return}
  if(!S.picks.length){$('#swing').innerHTML=`<div class="empty card">No stocks passed the filters on ${S.as_of}. Cash is a position too.</div>`;return}
  $('#swing').innerHTML = `<h2>Swing setups – data as of ${S.as_of}</h2>
   <p class="mute">Capital ₹${f(D.config.CAPITAL,0)}, risking ${D.config.RISK_PER_TRADE_PCT}% (₹${f(D.config.CAPITAL*D.config.RISK_PER_TRADE_PCT/100,0)}) per trade. Click a row for chart and plan.</p>
   <div class="tw"><table><thead><tr><th>#</th><th>Symbol</th><th>Setup</th><th>Score</th><th>Buy above</th><th>Stop</th><th>Target</th>
   <th>Risk</th><th>RSI</th><th>Vol</th><th>3M</th><th>Qty</th></tr></thead><tbody>
   ${S.picks.map((p,i)=>`<tr data-i="${i}"><td>${i+1}</td><td><b>${p.symbol}</b></td><td>${pill(p.setup)}</td><td>${p.score}</td>
    <td>${f(p.trigger)}</td><td class="dn">${f(p.stop)}</td><td class="up">${f(p.target)}</td><td>${f(p.risk_pct)}%</td>
    <td>${p.rsi}</td><td>${p.vol_x}x</td><td>${pct(p.ret_3m_pct)}</td><td>${p.qty}</td></tr>`).join('')}
   </tbody></table></div><div id="swd"></div>`;
  const pick=i=>{$('#swd').innerHTML=swingDetail(S.picks[i]);
    document.querySelectorAll('#swing tbody tr').forEach(r=>r.style.background=r.dataset.i==i?'var(--accbg)':'')};
  $('#swing tbody').onclick=e=>{const tr=e.target.closest('tr');if(tr){pick(+tr.dataset.i);$('#swd').scrollIntoView({behavior:'smooth'})}};
  pick(0);
})();

/* ---------------- intraday ---------------- */
(function(){
  const I=D.intraday;
  const warn=`<div class="note"><b>Delayed data.</b> Source: <b>${I?I.source:'yahoo'}</b>. Yahoo 5-minute data is delayed and may have gaps –
   use these signals to learn and paper-trade, not for live orders. See the <a href="#" onclick="show('guide');return false">Intraday &amp; APIs</a> tab for a live setup.</div>`;
  if(!I){$('#intraday').innerHTML=warn+'<div class="empty card">Not run yet. Run <code>python main.py intraday</code>.</div>';return}
  if(!I.signals.length){$('#intraday').innerHTML=warn+`<div class="empty card">No ORB/VWAP signals in session ${I.session} (${I.scanned} stocks scanned).</div>`;return}
  $('#intraday').innerHTML = warn+`<h2>Opening-range breakout signals – ${I.session} (last candle ${I.last_candle})</h2>
   <div class="tw"><table><thead><tr><th>Time</th><th>Symbol</th><th>Side</th><th>Entry</th><th>Stop</th><th>Target</th>
   <th>Vol</th><th>Qty</th><th>Outcome</th><th>P&amp;L</th></tr></thead><tbody>
   ${I.signals.map((s,i)=>`<tr data-i="${i}"><td>${s.time}</td><td><b>${s.symbol}</b></td><td>${pill(s.side)}</td><td>${f(s.entry)}</td>
    <td class="dn">${f(s.stop)}</td><td class="up">${f(s.target)}</td><td>${s.vol_x}x</td><td>${s.qty}</td><td>${pill(s.status)}</td><td>${pct(s.pnl_pct)}</td></tr>`).join('')}
   </tbody></table></div><div id="ind"></div>`;
  const pick=i=>{const s=I.signals[i],c=s.chart;
    $('#ind').innerHTML=`<div class="detail"><div class="card chart"><b>${s.symbol}</b> – 5-minute, ${I.session}
     ${chart(c,{label:s.symbol,lines:[{data:c.vwap,color:css('--acc')}],
      levels:[{v:s.or_high,color:css('--mute')},{v:s.or_low,color:css('--mute')},{v:s.target,color:css('--up')},{v:s.stop,color:css('--dn')}],
      legend:lg(css('--acc'),'VWAP')+lg(css('--mute'),'opening range')+lg(css('--up'),'target')+lg(css('--dn'),'stop')})}</div>
     <div class="card">${pill(s.side)} at ${s.time}<div class="lv">
      <span class="mute">Opening range</span><b>${f(s.or_low)} – ${f(s.or_high)}</b><span class="mute">VWAP at signal</span><b>${f(s.vwap)}</b>
      <span class="mute">Entry</span><b>${f(s.entry)}</b><span class="mute">Stop</span><b class="dn">${f(s.stop)}</b>
      <span class="mute">Target</span><b class="up">${f(s.target)}</b><span class="mute">Qty (risk ${D.config.INTRADAY_RISK_PCT}%)</span><b>${s.qty}</b>
      <span class="mute">Outcome</span><b>${s.status} @ ${f(s.exit)}</b><span class="mute">P&amp;L</span><b>${pct(s.pnl_pct)}</b></div></div></div>`};
  $('#intraday tbody').onclick=e=>{const tr=e.target.closest('tr');if(tr)pick(+tr.dataset.i)};
  pick(0);
})();

/* ---------------- track record ---------------- */
(function(){
  const H=D.history, st=D.stats;
  if(!H.length){$('#record').innerHTML='<div class="empty card">No picks recorded yet. Every daily run adds its picks here and tracks the outcome.</div>';return}
  $('#record').innerHTML = `<div class="grid">
   <div class="card"><div class="k">Picks recorded</div><div class="v">${st.total}</div></div>
   <div class="card"><div class="k">Open / pending</div><div class="v">${st.open} / ${st.pending}</div></div>
   <div class="card"><div class="k">Not triggered</div><div class="v">${st.not_triggered}</div></div>
   <div class="card"><div class="k">Win rate</div><div class="v">${st.win_rate==null?'–':st.win_rate+'%'}</div><div class="mute">${st.closed} closed trades</div></div>
   <div class="card"><div class="k">Avg / best / worst</div><div class="v" style="font-size:18px">${pct(st.avg_pnl)} ${pct(st.best)} ${pct(st.worst)}</div></div></div>
   <p class="mute">Simulated: entry only if the next session trades above the signal-day high; stop checked before target; time exit after ${D.config.MAX_HOLD_DAYS} sessions. Excludes brokerage and taxes.</p>
   <div class="tw"><table><thead><tr><th>Signal date</th><th>Symbol</th><th>Setup</th><th>Score</th><th>Fill</th><th>Stop</th><th>Target</th>
   <th>Status</th><th>Exit</th><th>Days</th><th>P&amp;L</th></tr></thead><tbody>
   ${H.map(r=>`<tr><td>${r.date}</td><td><b>${r.symbol}</b></td><td>${pill(r.setup)}</td><td>${r.score}</td><td>${f(r.fill)}</td>
     <td class="dn">${f(r.stop)}</td><td class="up">${f(r.target)}</td><td>${pill(r.status)}</td><td>${f(r.exit)}${r.exit_date?' <span class="mute">'+r.exit_date+'</span>':''}</td>
     <td>${r.days||'–'}</td><td>${pct(r.pnl_pct)}</td></tr>`).join('')}</tbody></table></div>`;
})();

/* ---------------- strategy ---------------- */
(function(){const c=D.config;
$('#strategy').innerHTML=`<div class="note">Full user guide (setup, daily routine, placing orders, settings, troubleshooting):
<a href="../docs/INSTRUCTIONS.md">docs/INSTRUCTIONS.md</a> in the bot folder.</div>
<h2>How the swing screener works</h2>
<p>Runs once a day after the close (3:45 PM IST or later) on the <b>${c.UNIVERSE}</b> universe using end-of-day data from Yahoo Finance.
Typical holding period: 3–15 sessions.</p>
<h3>1. Market regime</h3><p>Nifty 50 vs its 50 and 200-day EMAs. <b>Bullish</b> = above both (trade normally); <b>Neutral</b> = above 200 only (smaller size);
<b>Bearish</b> = below 200 (most long setups fail – stay light or in cash).</p>
<h3>2. Hard filters</h3><ul><li>Price ≥ ₹${c.MIN_PRICE}; 20-day average turnover ≥ ₹${c.MIN_AVG_TURNOVER_CR} crore (so you can get in and out).</li>
<li>Close above the 200 EMA and 50 EMA above 200 EMA (long-term uptrend only).</li></ul>
<h3>3. Setups</h3><table><tr><th>Setup</th><th>Rule</th><th>Idea</th></tr>
<tr><td>${pill('Breakout')}</td><td>Close above the prior 20-day high on ≥1.5× average volume</td><td>New buying interest pushes price out of a range.</td></tr>
<tr><td>${pill('Pullback')}</td><td>In an uptrend, the low touches the 20 EMA and the day closes green and higher</td><td>Buy the dip inside a trend at a defined risk.</td></tr></table>
<h3>4. Score (0–100)</h3><table><tr><th>Factor</th><th>Points</th></tr>
<tr><td>EMA20 above EMA50</td><td>+15</td></tr><tr><td>50 EMA rising (vs 10 days ago)</td><td>+10</td></tr>
<tr><td>3-month return vs Nifty: &gt;10% / &gt;0%</td><td>+15 / +8</td></tr>
<tr><td>Breakout (+ up to 10 extra for heavy volume) / Pullback (+5 if volume ≥1.2×)</td><td>+25–35 / +30–35</td></tr>
<tr><td>RSI between 50 and 70</td><td>+15</td></tr><tr><td>MACD histogram positive and rising</td><td>+10</td></tr>
<tr><td>RSI above 75 (overbought)</td><td>−10</td></tr><tr><td>Close more than 3 ATR above the 20 EMA (chasing)</td><td>−15</td></tr></table>
<p>Only setups scoring ≥ ${c.MIN_SCORE} are listed; the top ${c.TOP_N} are shown.</p>
<h3>5. Levels and position size</h3><ul>
<li><b>Buy above:</b> signal-day high – wait for confirmation next session.</li>
<li><b>Stop:</b> the higher of (close − ${c.ATR_STOP_MULT}×ATR14) and just under the 10-day low. Setups needing a stop wider than ${c.MAX_STOP_PCT}% are skipped.</li>
<li><b>Target:</b> ${c.REWARD_RISK}× the risk. With a 2:1 payoff you break even at a ~34% win rate (before costs).</li>
<li><b>Quantity:</b> (capital × ${c.RISK_PER_TRADE_PCT}%) ÷ (entry − stop), capped at your capital.</li></ul>
<h3>Daily routine</h3><ol><li>After 3:45 PM: double-click <code>run_daily.bat</code> (or let Task Scheduler run it).</li>
<li>Review the picks: chart, news, upcoming results. Drop anything you don't understand.</li>
<li>Next morning: place a buy-stop above the trigger with a stop-loss order (or GTT).</li>
<li>Manage open trades from the Track record tab.</li></ol>
<h3>Settings</h3><p>All numbers above come from <code>config.py</code>. Edit and re-run.</p>
<div class="note">Past behaviour of a rule set does not guarantee future results. Start with paper trades, then small size.</div>`;})();

/* ---------------- intraday guide ---------------- */
$('#guide').innerHTML=`<h2>Turning this into an intraday bot</h2>
<p>Swing trading works on end-of-day data and decisions you make in the evening. Intraday is very different: decisions happen
within seconds, every position must be closed the same day, and costs and slippage eat a much larger share of each trade.
The <b>Intraday</b> tab already runs an Opening Range Breakout + VWAP strategy on <i>delayed</i> 5-minute data so you can study it.
To run it live you need the pieces below.</p>

<h3>1. What you need</h3><table><tr><th>Need</th><th>Why</th><th>Options</th></tr>
<tr><td><b>Real-time market data</b></td><td>Yahoo/free sources are delayed – useless for live entries.</td><td>Broker WebSocket feed (ticks/1-min), or an NSE-authorised vendor (TrueData, Global Datafeeds).</td></tr>
<tr><td><b>Broker trading API</b></td><td>To place/modify/cancel orders and read positions from code.</td><td>See broker table below.</td></tr>
<tr><td><b>Historical intraday data</b></td><td>To backtest 1–5 min strategies over 6–12+ months before going live.</td><td>Broker historical-candle APIs, vendor data.</td></tr>
<tr><td><b>Always-on machine + static IP</b></td><td>Bot must run 9:00–15:30 without sleep/VPN drops; SEBI rules require API orders from a registered static IP.</td><td>Office/home PC with static IP, or a cloud VM in Mumbai (e.g. AWS ap-south-1) with an elastic IP.</td></tr>
<tr><td><b>Daily login automation</b></td><td>Broker access tokens expire every day; login needs 2FA/TOTP.</td><td>Run the OAuth login each morning; keep secrets in environment variables, never in code.</td></tr>
<tr><td><b>Risk controls</b></td><td>A bug can lose money fast.</td><td>Max loss per day, max open positions, max orders/min, kill switch, square-off by 15:15.</td></tr>
<tr><td><b>Alerts &amp; logs</b></td><td>You must know instantly when something fails.</td><td>Telegram/email alerts, log every order and error, SQLite for trades.</td></tr></table>

<h3>2. Broker APIs in India (check current terms – they change)</h3>
<table><tr><th>Broker</th><th>API</th><th>Cost (approx.)</th><th>Notes</th></tr>
<tr><td>Zerodha</td><td>Kite Connect</td><td>Paid monthly subscription for live + historical data; a free "personal" tier allows orders without market data</td><td>Most widely used, mature Python library <code>kiteconnect</code>, WebSocket ticker.</td></tr>
<tr><td>Upstox</td><td>Upstox API v2/v3</td><td>Free for account holders</td><td>WebSocket market feed, historical + intraday candles. Adapter included: <code>bot/brokers/upstox.py</code>.</td></tr>
<tr><td>Angel One</td><td>SmartAPI</td><td>Free</td><td>WebSocket feed, historical candles, TOTP login.</td></tr>
<tr><td>Dhan</td><td>DhanHQ</td><td>Trading API free; data API may need a subscription</td><td>Good docs, super orders (entry+SL+target).</td></tr>
<tr><td>Fyers</td><td>Fyers API v3</td><td>Free</td><td>WebSocket, historical data, popular with algo hobbyists.</td></tr>
<tr><td>ICICI Direct</td><td>Breeze API</td><td>Free</td><td>Historical 1-sec/1-min data available.</td></tr>
<tr><td>Kotak / Finvasia</td><td>Kotak Neo / Shoonya</td><td>Free</td><td>Zero/low brokerage options.</td></tr></table>
<p>Tip: pick the broker you already trade with. An API is only as good as its uptime on volatile days.</p>

<h3>3. Regulations (SEBI retail algo framework)</h3><ul>
<li>From 2025 SEBI requires retail API/algo orders to go through your broker, be tagged, and come from a <b>whitelisted static IP</b>.</li>
<li>Strategies that exceed the exchange's orders-per-second threshold must be <b>registered</b> with the exchange through the broker.</li>
<li>Selling "black-box" algo signals to others requires SEBI Research Analyst registration. Personal use of your own algo is fine.</li>
<li>Rules are being phased in – read your broker's latest notice before going live.</li></ul>

<h3>4. Costs and tax</h3><ul>
<li>Per trade: brokerage (often ₹20 or 0.03%), STT on the sell side, exchange charges, SEBI fee, GST and stamp duty. On a ₹1 lakh round trip this is roughly ₹40–70.</li>
<li>Slippage on market orders at breakouts is often 0.05–0.2%. A strategy that makes 0.3% per trade on paper can be break-even live.</li>
<li>Intraday equity profit is taxed as <b>speculative business income</b> at your slab rate; keep a P&amp;L statement and consider a tax advisor.</li>
<li>Intraday (MIS) margin gives leverage – it magnifies losses as much as gains.</li></ul>

<h3>5. Architecture of a live intraday bot</h3>
<table><tr><th>Component</th><th>Job</th><th>In this project</th></tr>
<tr><td>Auth</td><td>Daily login → access token</td><td>env vars <code>UPSTOX_ACCESS_TOKEN</code> / <code>KITE_*</code></td></tr>
<tr><td>Data feed</td><td>WebSocket ticks → 1/5-min candles in memory</td><td><code>bot/brokers/*.py</code> (candles via REST today)</td></tr>
<tr><td>Strategy</td><td>Compute OR, VWAP, signals on each closed candle</td><td><code>bot/intraday.py</code></td></tr>
<tr><td>Risk manager</td><td>Size positions, daily loss limit, max trades, kill switch</td><td>to add</td></tr>
<tr><td>Order manager</td><td>Place entry + stop-loss order, track fills, square off at 15:15</td><td><code>bot/brokers/paper.py</code> (paper only)</td></tr>
<tr><td>Scheduler</td><td>Start 9:00, stop 15:30, only on trading days</td><td>Windows Task Scheduler</td></tr>
<tr><td>Monitoring</td><td>Logs, Telegram alerts, dashboard</td><td><code>reports/dashboard.html</code></td></tr></table>

<h3>6. Step-by-step path</h3><ol>
<li>Open an API-enabled account (Upstox/Angel/Fyers are free to start), get API key + secret.</li>
<li>Set <code>INTRADAY_DATA_SOURCE = "upstox"</code> in <code>config.py</code> and your token in an environment variable; run <code>python main.py intraday</code>.</li>
<li>Download 6–12 months of 5-minute data and backtest the ORB/VWAP rules <b>with costs and slippage</b>.</li>
<li>Paper trade live for at least 4 weeks with <code>PaperBroker</code>; compare to the backtest.</li>
<li>Only then add real order placement with your broker's SDK, starting with 1 share / tiny size, a hard daily loss limit and a manual kill switch.</li></ol>
<div class="note">Most retail intraday traders lose money (SEBI's own studies of F&amp;O and intraday traders show this). Treat this as a learning project first.</div>`;

let t='overview'; try{t=localStorage.getItem('tab')||t}catch(e){}
if(location.hash) t=location.hash.slice(1);
show(TABS.some(x=>x[0]===t)?t:'overview');
</script></body></html>"""
