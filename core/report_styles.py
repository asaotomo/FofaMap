"""Styles embedded directly in each offline HTML report."""

from core.alive_status import ALIVE_HTML_COLORS

CSS = """
:root {
  --ink: #102943; --text: #223c54; --muted: #50657a; --line: #dce5eb;
  --blue: #076c72; --wash: #f3f7fa; --mono: "SF Mono", Consolas, ui-monospace, monospace;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 88px; }
body {
  margin: 0; color: var(--text); background: #edf2f6;
  font: 15px/1.64 -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
  font-variant-numeric: tabular-nums; -webkit-font-smoothing: antialiased;
}
button, select, input { color: inherit; font: inherit; }
a:focus-visible, button:focus-visible, summary:focus-visible, select:focus-visible { outline: 3px solid #008892; outline-offset: 2px; }
.skip { position: absolute; left: 16px; top: -60px; background: white; padding: 6px 10px; z-index: 30; }
.skip:focus { top: 8px; }
.nav { position: sticky; top: 0; z-index: 20; background: #fff; border-bottom: 1px solid var(--line); }
.nav .brand { flex: none; }
.nav-inner,.sheet { width: min(1160px,100% - 56px); margin: 0 auto; }
.nav-inner,.brand,.actions,.actions button,.rail { display: flex; align-items: center; }
.nav-inner { min-height: 64px; gap: 32px; }
.brand { gap: 9px; font-size: 19px; font-weight: 750; letter-spacing: -.04em; color: var(--ink); }
.nav a { text-decoration: none; white-space: nowrap; }
.nav-mark { width: 21px; height: 29px; object-fit: contain; }
.rail { min-width: 0; gap: 22px; overflow: auto; scrollbar-width: thin; }
.rail a { border-bottom: 3px solid transparent; padding: 20px 0 16px; color: var(--muted); font-size: 14px; }
.rail a[aria-current],.rail a:hover { color: var(--blue); border-color: currentColor; }
.rail a[aria-current] { font-weight: 650; }
.actions { margin-left: auto; gap: 10px; white-space: nowrap; }
.lang,.actions button { font-size: 13px; padding: 6px 12px; border-radius: 6px; border: 1px solid var(--line); }
.lang { color: var(--text); }
.actions button { gap: 7px; border-color: var(--ink); color: white; background: var(--ink); cursor: pointer; }
.actions button:hover { background: var(--blue); }
.sheet { margin: 26px auto 48px; overflow-wrap: anywhere; }
main { display: flex; flex-direction: column; counter-reset: chapter; }
main > section,footer,.timeline {
  padding: 28px 34px; margin-top: 18px; background: #fff; border-radius: 13px; border: 1px solid var(--line);
  box-shadow: 0 2px 4px #122d4604;
}
.hero {
  order: -3; position: relative; isolation: isolate; overflow: hidden; border: 0;
  display: grid; grid-template-columns: minmax(0,1fr) minmax(300px,32%); align-items: center; gap: 28px;
  margin: 0; padding: 26px 34px; border-radius: 14px 14px 0 0; color: #fff;
  background: linear-gradient(114deg,#0e233f 14%,#123652 62%,#0b505d);
}
.contours { position: absolute; inset: 0; width: 100%; height: 100%; fill: none; stroke: #7bede4; opacity: .13; z-index: -1;
  mask-image: linear-gradient(90deg,transparent 10%,#000 58%,#0005 88%); }
.eyebrow { color: #83ebd8; font-size: 13px; font-weight: 650; letter-spacing: .14em; text-transform: uppercase; margin: 0; }
.eyebrow span { display: inline-block; width: 27px; height: 2px; margin: 0 12px 4px 0; background: currentColor; }
.hero h1 { margin: 14px 0 18px; font-size: clamp(28px,3.1vw,40px); letter-spacing: -.01em; line-height: 1.27; text-wrap: balance; }
:lang(en) h1 { letter-spacing: -.032em; }
.run-meta { display: flex; align-items: center; flex-wrap: wrap; gap: 6px 10px; font-size: 14px; margin: 0; color: #eff8ff; }
.run-status { display: inline-flex; gap: 7px; align-items: center; color: #a9efdf; font-weight: 650; }
.run-status::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: currentColor; }
.run-status.attention { color: #ffda93; }
.generated { color: #d9e7f6; font-size: 13px; }
.runid { font: 12px/1.5 var(--mono); margin: 7px 0 0; color: #bdcfdf; }
.hero-chart { border-left: 1px solid #ffffff36; padding: 4px 0 4px 25px; }
.hero-chart > p { margin: 0; font-weight: 600; font-size: 14px; color: #e4f6fd; }
.hero-chart > div { display: flex; align-items: center; gap: 12px; }
.donut { width: 48%; max-width: 142px; }
.legend { list-style: none; margin: 0; padding: 0; flex: 1; }
.legend li,.response-key li { display: flex; align-items: center; gap: 8px; font-size: 13px; }
.legend li { margin: 5px 0; color: #e6f2ff; }
.legend b { margin-left: auto; color: white; }
.legend i,.response-key i { display: inline-block; flex: none; width: 8px; height: 8px; border-radius: 2px; }
.readout { font-size: clamp(36px,4vw,58px); font-weight: 700; line-height: 1.45; }
.source-note { order: -1; display: flex; align-items: center; justify-content: space-between; gap: 14px;
  font-size: 13px; padding: 11px 22px; border: 1px solid var(--line); border-top: 0;
  color: var(--muted); border-radius: 0 0 14px 14px; background: #f9fbfc; }
.asset-jump { flex: none; color: var(--blue); font-weight: 650; text-decoration: none; }
.asset-jump:hover { text-decoration: underline; text-underline-offset: 4px; }
.asset-jump span { margin-left: 3px; font-size: 16px; }
.metrics { order: -2; display: grid; grid-auto-flow: column; grid-auto-columns: minmax(0,1fr);
  padding: 18px 0; border-radius: 0; border-top: 0; margin: 0; }
.metrics article { padding: 0 21px; border-left: 1px solid var(--line); }
.metrics article:first-child { border: none; }
.metrics strong { display: block; font-size: clamp(22px,2.1vw,30px); color: var(--accent); line-height: 1.42; letter-spacing: -.03em; }
.metrics p { margin: 0; font-weight: 600; font-size: 14px; }
.metrics span,.fine,.meta,.section-head p,.response-key small { font-size: 13px; color: var(--muted); }
.metrics span { display: block; font-size: 12px; line-height: 1.45; }
.section-head { margin-bottom: 18px; }
.section-head h2 { margin: 0; color: var(--ink); font-size: 23px; letter-spacing: -.02em; line-height: 1.35; }
.section-head h2::before { counter-increment: chapter; content: counter(chapter,decimal-leading-zero);
  display: inline-block; color: var(--blue); font: 600 16px/1 var(--mono); margin-right: 12px;
  border-right: 1px solid #aac2cc; padding-right: 12px; vertical-align: 2px; }
.section-head p { margin: 5px 0 0; }
.section-head p:empty { display: none; }
.receipt { display: flex; flex-wrap: wrap; gap: 7px 24px; padding: 11px 16px; margin: 0 0 18px;
  background: var(--wash); border-radius: 8px; break-inside: avoid; }
.receipt div { display: flex; gap: 12px; align-items: baseline; flex: 1 1 auto; }
.receipt dt { color: var(--muted); font-size: 13px; }
.receipt dd { margin: 0; font: 650 14px/1.5 var(--mono); color: var(--ink); }
.plan-gap { margin: 0 0 16px; padding: 10px 14px; border-left: 3px solid #bd7e1c; color: #77490e; background: #fff7e8; }
.citations { margin: 16px 0 0; padding-left: 1.6em; }
.citations li { padding-left: 4px; break-inside: avoid; }
.citations li + li { border-top: 1px solid var(--line); margin-top: 10px; padding-top: 10px; }
.citations li::marker, .citations a { color: var(--blue); font-weight: 600; text-underline-offset: 3px; }
.brief-grid,.scope-grid,.chart-grid,.notes { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 16px; }
.brief-grid { grid-template-columns: 1fr 1fr; gap: 30px; }
.brief-facts p { margin: 0 0 11px; }
.brief-facts p:first-child { font-size: 17px; color: var(--ink); font-weight: 600; }
.follow-up { padding: 16px 22px; background: #eff8f6; border-left: 3px solid #108579; border-radius: 0 8px 8px 0; }
.follow-up h3 { margin: 0 0 8px; font-size: 15px; color: #105d58; }
.follow-up ol { margin: 0; padding-left: 1.3em; font-size: 14px; }
.follow-up li { padding-left: 3px; }
.follow-up li::marker { color: var(--blue); font-weight: 700; }
.follow-up li + li { margin-top: 6px; }
.response-bar { display: flex; gap: 2px; height: 12px; border-radius: 4px; overflow: hidden; }
.responsive { background: #0c817a; }
.unresponsive { background: #657e9a; }
.inconclusive { background: #d99a32; }
.response-key { display: flex; list-style: none; flex-wrap: wrap; margin: 12px 0 18px; gap: 8px 30px; padding: 0; }
.response-key b { font-size: 16px; color: var(--ink); }
.response-notes p { margin: 6px 0; font-size: 14px; }
.response-notes p:last-child { color: var(--muted); font-size: 13px; }
.method { margin: 14px 0; }
.kicker { font-size: 13px; font-weight: 600; margin: 0 0 5px; }
.query { font: 13px/1.6 var(--mono); background: var(--wash); padding: 12px 16px; border-radius: 6px; margin: 0; }
.meta { margin: 10px 0; }
.lead-note { margin: 0 0 12px; font-size: 16px; }
.scope-grid { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 12px; }
.scope-grid article, .boundary {
  padding: 14px 16px; border-radius: 8px; border: 1px solid var(--line);
  background: #fff;
}
.scope-grid h3 { margin: 0 0 8px; font-size: 16px; }
.scope-grid ul { margin: 0; padding-left: 1.1rem; }
.scope-grid li { margin: 4px 0; font-size: 14px; }
.scope-grid .grade-key { list-style: none; padding: 0; }
.grade-key li { display: flex; align-items: baseline; gap: 10px; }
.grade-key .tag { flex: none; min-width: 54px; text-align: center; }
:lang(en) .grade-key .tag { min-width: 86px; }
.scope-grid .wide { grid-column: 1 / -1; }
.picks { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 10px; }
.pick { padding: 12px; border-radius: 8px; background: #fff; border: 1px solid var(--line); }
.pick strong, .pick em { display: block; }
.pick strong { margin-top: 8px; font-size: 13px; overflow-wrap: anywhere; }
.pick em { margin-top: 4px; color: var(--muted); font-style: normal; font-size: 12px; }
.boundary { margin-top: 12px; }
.coverage { background: #fffbf2; border-color: rgba(255, 159, 10, .28); }
.boundary strong { display: block; margin-bottom: 4px; }
.boundary p { margin: 0; font-size: 14px; }
.table-tools { display: flex; justify-content: flex-end; align-items: center; flex-wrap: wrap; gap: 8px; margin: 0 0 8px; }
.table-hint { margin: 0 0 8px; font-size: 12px; }
.column-picker { display: inline-flex; align-items: center; gap: 6px; font-size: 12px; color: var(--muted); }
.column-picker select { max-width: 180px; padding: 5px 8px; border: 1px solid var(--line); border-radius: 8px; background: #fff; }
.sort-column { border: 0; padding: 0; background: transparent; color: inherit; font: inherit; text-align: inherit; cursor: pointer; }
th[aria-sort="ascending"], th[aria-sort="descending"] { color: var(--blue); }
.export-column, .reset-order {
  border: 1px solid var(--line); border-radius: 6px; padding: 8px 12px;
  background: #fff; color: var(--text); font: inherit; font-size: 12px; cursor: pointer;
}
.export {
  border: 1px solid var(--blue); background: var(--blue); color: white;
  border-radius: 6px; padding: 8px 12px; font: inherit; font-size: 12px; font-weight: 700; cursor: pointer;
}
.export:hover { background: var(--ink); }
#charts { display: flex; flex-direction: column; gap: 18px; }
#charts > .section-head { margin: 0; }
#charts > .note.analysis { margin: 0; padding: 18px 20px 16px; }
#charts .conclusion { margin: 10px 0 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 8px; }
#charts .conclusion li { margin: 0; font-size: 15px; line-height: 1.65; }
.chart {
  padding: 14px 16px 10px; border-radius: 8px;
  background: #fff;
  border: 1px solid var(--line);
}
.chart h3 { margin: 0 0 10px; font-size: 15px; font-weight: 700; }
.bar-row { display: grid; grid-template-columns: minmax(74px, 34%) 1fr auto; gap: 8px; align-items: center; margin: 10px 0; }
.bar-name, .bar-num { font-size: 12px; }
.bar-name { color: var(--text); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.bar-num { color: var(--muted); font-variant-numeric: tabular-nums; }
.bar-track { height: 9px; border-radius: 3px; background: #e8edf4; overflow: hidden; }
.bar-fill { display: block; height: 100%; border-radius: 99px; }
.notes { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 12px; }
.note { border-radius: 8px; padding: 16px 18px 8px; border: 1px solid var(--line); }
.note.analysis { grid-column: 1 / -1; background: var(--wash); }
.note.review { background: #f8f9fc; }
.note.advice { background: #eff8f6; }
.note.empty { background: #f8fafc; }
.note h3 { margin: 0 0 8px; font-size: 17px; font-weight: 700; letter-spacing: -.02em; }
.note h4 { margin: 14px 0 4px; font-size: 15px; }
.note p, .note li { font-size: 15px; }
.note ol, .note ul { margin: 8px 0 0; padding-left: 1.15rem; }
.note li + li { margin-top: 6px; }
.note code, td code { font-family: var(--mono); font-size: .86em; overflow-wrap: anywhere; }
.fine { margin: 12px 0 0; font-size: 13px; color: var(--muted); }
.warn { color: #d70015; font-size: 15px; }
.filter-panel { padding: 16px; background: var(--wash); border-radius: 9px; }
.asset-scope:not([hidden]) { display: flex; justify-content: space-between; gap: 12px; margin-bottom: 12px; font-size: 14px; }
.asset-scope a,.entity-list a,.entity-list .entity-jump { color: var(--blue); text-underline-offset: 3px; }
.asset-scope a { flex: none; }
.entity-list { list-style: none; padding: 0; }
.entity-list li { padding: 15px 0; border-top: 1px solid var(--line); break-inside: avoid; }
.entity-list li:target { background: #f1f9f8; box-shadow: 0 0 0 6px #f1f9f8; }
.entity-list small,.entity-list .entity-jump { margin-left: 10px; font-size: 13px; }
.entity-list p,.entity-list blockquote { margin: 6px 0 0; font-size: 14px; }
.entity-list blockquote { padding-left: 12px; border-left: 2px solid #b6cdd6; color: var(--muted); }
.entity-list code { display: inline-block; max-width: 100%; font-size: 13px; color: var(--blue); margin-right: 6px; }
.filter-row,.grade-options,.filter { display: flex; align-items: center; gap: 10px; }
.grade-options,.filter-row { flex-wrap: wrap; }
.grade-options { gap: 8px; margin-bottom: 14px; }
.grade-options label { position: relative; }
.grade-options input { position: absolute; inset: 0; margin: 0; opacity: 0; width: 100%; height: 100%; cursor: pointer; }
.grade { display: inline-flex; align-items: center; gap: 9px; background: white; border: 1px solid #c9d7de;
  padding: 6px 12px; border-radius: 7px; font-size: 13px; font-weight: 550; }
.grade b { font-size: 12px; }
.grade-options label:hover .grade { border-color: var(--blue); }
.grade-options input:checked + .grade { color: white; border-color: var(--ink); background: var(--ink); }
.grade-options input:focus-visible + .grade { outline: 2px solid var(--blue); outline-offset: 2px; }
.filter { min-width: 0; font-size: 14px; color: var(--muted); }
.filter input {
  height: 38px; width: 320px; min-width: 0; border: 1px solid #adbfcd; border-radius: 6px;
  background: white; color: var(--text); padding: 0 12px; font: inherit; font-size: 15px;
}
.filter input::placeholder { color: var(--muted); }
.filter input:focus { outline: 2px solid var(--blue); background: #fff; }
#clear-filters { border: 0; background: transparent; color: var(--blue); font-size: 13px; cursor: pointer; padding: 6px; }
#assets button:disabled { background: var(--wash); border-color: var(--line); color: var(--muted); cursor: default; }
#asset-count { margin: 0 0 0 auto; font-size: 14px; color: var(--ink); font-weight: 650; }
.share-note { margin: 10px 0 14px; color: var(--muted); font-size: 13px; }
#no-matches { padding: 14px; text-align: center; border: 1px dashed #afc0d0; border-radius: 6px; color: var(--muted); }
#assets .table-block { display: grid; grid-template-columns: minmax(0,1fr) auto; align-items: center; gap: 10px; }
#assets .table-tools,#assets .table-hint { margin: 0; }
#assets .table-wrap { grid-column: 1/-1; min-width: 0; }
.table-wrap { max-height: 640px; overflow: auto; overflow-wrap: normal; border: 1px solid var(--line); border-radius: 8px; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th, td { padding: 10px 12px; border-bottom: 1px solid var(--line); text-align: left; vertical-align: top; }
th { color: var(--muted); font-size: 12px; font-weight: 700; background: #f6f8fc; }
@media screen {
  thead th { position: sticky; top: 0; z-index: 1; }
  td:has([data-export][title]) { min-width: 220px; }
  td .tag { white-space: nowrap; }
  #asset-table td:not(:last-child) { overflow-wrap: break-word; }
  #asset-table td:nth-child(2) { min-width: 148px; }
  #asset-table :is(th,td):last-child { position: sticky; right: 0; box-shadow: -1px 0 var(--line), -7px 0 12px -9px #132d4c66; }
  #asset-table th:last-child { z-index: 2; }
  #asset-table td:last-child { background: white; }
  #asset-table tr:nth-child(even) td:last-child { background: #f9fbfc; }
  #asset-table tr:hover td:last-child { background: #f8fbff; }
  #assets .table-wrap { scroll-padding-right: 102px; }
}
tr:last-child td { border-bottom: none; }
tbody tr:hover td { background: #f8fbff; }
code { font-family: var(--mono); }
.tag { display: inline-block; border-radius: 6px; padding: 2px 8px; font-size: 12px; font-weight: 700; }
.high,.confidence-high { --grade: #17614f; --tint: #e1f3ed; }
.mid,.confidence-mid { --grade: #205f77; --tint: #e2f2f8; }
.watch,.confidence-watch { --grade: #80520d; --tint: #fff1d6; }
.low,.confidence-low { --grade: #425c7c; --tint: #e7eef8; }
.neutral,.confidence-neutral { --grade: #555d66; --tint: #edf0f2; }
.tag { color: var(--grade, var(--text)); background: var(--tint, var(--wash)); }
.grade { color: var(--grade, var(--ink)); }
#asset-table tr[data-grade] { color: var(--grade); }
#asset-table td .tag { min-width: 48px; text-align: center; }
.muted { color: var(--muted); }
.facts { display: flex; flex-wrap: wrap; gap: 8px; list-style: none; margin: 0 0 12px; padding: 0; }
.facts li {
  background: #f4f7fb; border: 1px solid var(--line); border-radius: 6px;
  padding: 8px 12px; font-size: 13px; line-height: 1.35;
}
.section-head.scan-head { display: flex; align-items: center; justify-content: space-between; gap: 16px; margin-bottom: 16px; }
.section-head.scan-head h2 { margin: 0; }
#decision .facts { margin: 0; gap: 10px; }
#decision .artifact, #decision .scan-reason { margin: 14px 0 0; font-size: 14px; line-height: 1.5; }
#decision .artifact { color: var(--muted); overflow-wrap: anywhere; }
#decision .artifact code { font-size: 12px; }
.scan-findings { display: flex; flex-direction: column; gap: 16px; margin-top: 22px; }
.scan-findings > h3 { margin: 0; font-size: 17px; font-weight: 700; letter-spacing: -.02em; }
.scan-findings > p { margin: 0; line-height: 1.5; }
.scan-findings .table-block { display: flex; flex-direction: column; gap: 10px; }
.scan-findings .table-tools, .scan-findings .fine, .scan-findings .note { margin: 0; }
.scan-findings .note h3 { margin-bottom: 8px; }
th.tight, td.tight { white-space: nowrap; width: 1%; }
.pills { display: flex; flex-wrap: wrap; gap: 6px; }
.pills span {
  display: inline-block; padding: 3px 8px; border-radius: 6px;
  background: #f4f7fb; border: 1px solid var(--line); font-size: 12px; line-height: 1.4;
}
.timeline { margin-top: 16px; padding: 12px 16px; border-radius: 8px; background: #f6f8fc; border: 1px solid var(--line); }
.timeline summary { cursor: pointer; font-size: 15px; font-weight: 700; }
.timeline ol { margin: 10px 0 4px; padding-left: 1.2rem; }
.timeline li { margin: 10px 0; font-size: 14px; }
.timeline span { display: inline-block; min-width: 88px; margin-right: 8px; color: var(--blue); font-size: 12px; font-weight: 700; }
.footer-brand { display: flex; align-items: center; gap: 14px; }
.footer-mark { width: 34px; height: 44px; object-fit: contain; flex: none; }
.footer-id strong, .footer-id span { display: block; }
.footer-id strong { color: var(--ink); font-size: 16px; letter-spacing: -.02em; }
.footer-id span { margin-top: 2px; color: var(--text); font-size: 13px; font-weight: 650; }
.footer-links { display: flex; gap: 8px; margin-left: auto; }
.footer-links a {
  color: var(--blue); text-decoration: none; font-size: 13px; font-weight: 650;
  border: 1px solid rgba(0, 113, 227, .22); border-radius: 6px; padding: 8px 12px; background: #fff;
}
.footer-links a:hover { background: #f3f8ff; }
.footer-line { margin: 14px 0 0; color: var(--text); font-size: 13px; }
.footer-meta {
  display: flex; justify-content: space-between; align-items: baseline; gap: 16px;
  margin-top: 12px; padding-top: 12px; border-top: 1px solid var(--line);
}
.footer-meta p { margin: 0; line-height: 1.5; }
footer { color: var(--muted); font-size: 12px; }
th { white-space: nowrap; }
td { min-width: 58px; max-width: 32rem; overflow-wrap: anywhere; }
td:first-child { min-width: auto; }
tbody tr:nth-child(even) { background: #f9fbfc; }
@media screen and (max-width: 1060px) {
  .nav-inner { flex-wrap: wrap; gap: 0 16px; padding-top: 10px; }
  .rail { width: 100%; order: 3; }
  .rail a { padding: 10px 0 8px; }
  html { scroll-padding-top: 108px; }
  .metrics { grid-template-columns: repeat(3,minmax(0,1fr)); grid-auto-flow: row; row-gap: 18px; }
  .metrics article:nth-child(4):not(:last-child),.metrics:has(article:nth-child(4):last-child) article:nth-child(3) { border: none; }
  .metrics:has(article:nth-child(4):last-child) { grid-template-columns: repeat(2,minmax(0,1fr)); }
  .hero { padding: 25px; }
  .sheet { margin-top: 18px; }
  .picks { grid-template-columns: repeat(2,minmax(0,1fr)); }
}
@media screen and (max-width: 780px) {
  .nav-inner,.sheet { width: calc(100% - 26px); }
  main > section:not(.metrics),footer { padding: 20px; }
  .hero,.brief-grid,.scope-grid,.chart-grid,.notes { grid-template-columns: minmax(0,1fr); gap: 14px; }
  .hero-chart { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between;
    padding: 12px 0 0; border-left: 0; border-top: 1px solid #ffffff36; gap: 2px 18px; }
  .hero-chart > div:has(.donut) { flex: 1 1 240px; }
  .hero-chart .donut { width: min(32%,116px); }
  .legend { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 2px 16px; }
  .legend li { margin: 0; }
  .source-note { padding: 12px 17px; }
  .metrics article { padding: 0 14px; }
  .section-head.scan-head,.footer-brand,.footer-meta { flex-wrap: wrap; }
  .footer-links { margin-left: 0; }
  .section-head h2 { font-size: 21px; }
  .section-head h2::before { font-size: 14px; }
  .table-tools { justify-content: flex-start; }
  #assets .table-block { grid-template-columns: minmax(0,1fr); }
  .receipt div { flex-basis: 100%; justify-content: space-between; }
  .column-picker { max-width: 100%; }
  .column-picker select { min-width: 0; }
  .filter,.lang { white-space: nowrap; }
}
@media screen and (max-width: 560px) {
  .metrics { grid-template-columns: repeat(2,minmax(0,1fr)); }
  .metrics article:nth-child(4) { border-left: 1px solid var(--line); }
  .metrics article:nth-child(odd) { border: 0; }
  .metrics article:nth-child(3):last-child { grid-column: 1/-1; }
  .brand { font-size: 16px; gap: 5px; }
  .actions { gap: 5px; }
  .actions button,.lang { padding: 5px 8px; font-size: 12px; }
  .rail { gap: 18px; }
  .hero-chart > div:has(.donut) { flex-basis: 100%; }
  .picks,.legend { grid-template-columns: minmax(0,1fr); }
  .legend { gap: 3px; }
  .hero-chart .donut { width: 39%; }
  .hero h1 { font-size: 25px; }
  .filter { width: 100%; }
  .filter input { flex: 1; font-size: 16px; }
  .filter-panel { padding: 12px; }
  .grade-options label { flex: 1 0 26%; }
  .grade { width: 100%; justify-content: center; }
  .grade { gap: 6px; padding: 6px 9px; }
  #assets .table-tools { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); }
  #assets .column-picker select { flex: 1; }
  #assets .table-tools button { padding: 8px 4px; }
  #asset-table :is(td,th) { padding: 9px 7px; }
  #asset-table td:first-child { width: 1%; }
  #asset-table td:nth-child(2) { min-width: min(220px, 100vw - 187px); }
  #asset-table:lang(zh-CN) td:nth-child(2) { min-width: min(260px, 100vw - 160px); }
  .generated { flex-basis: 100%; }
  .source-note { align-items: flex-start; flex-direction: column; gap: 4px; }
  .eyebrow { font-size: 11px; }
  .runid { font-size: 11px; }
  .run-meta { font-size: 13px; }
  .brief-facts p:first-child { font-size: 16px; }
  main > section:not(.metrics),footer { padding: 18px 16px; }
  .footer-mark { width: 25px; }
  .footer-links a { padding: 6px 9px; }
}
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
@page { size: A4; margin: 14mm 12mm; }
@media print {
  body { background: #fff; font-size: 10pt; print-color-adjust: exact; -webkit-print-color-adjust: exact; }
  .nav,.skip,.filter,.grade-options,#clear-filters,.share-note,.asset-jump,.table-tools,.table-hint,.contours,.footer-links,
  .run-status::before,.entity-jump,.asset-scope a { display: none; }
  #assets .table-block { display: block; }
  .filter-panel { padding: 0; background: none; }
  .receipt { margin: 0 0 8px; gap: 4px 12px; }
  .receipt dt,.receipt dd { font-size: 9pt; }
  .receipt div { gap: 6px; }
  .sheet { width: 100%; margin: 0; }
  main { display: block; }
  main > section,footer { padding: 12px 0; margin: 0; box-shadow: none; border: 0; border-radius: 0; }
  .hero { background: #fff; border-top: 4px solid var(--blue); grid-template-columns: minmax(0,1fr) 235px; gap: 10px; }
  .hero,.hero *,.hero .run-status,.hero .hero-chart p,.hero .legend li,.hero .legend b { color: var(--ink); }
  #asset-table td .tag { min-width: 0; }
  main > .hero { padding: 10px 0; border-radius: 0; }
  #charts { display: block; }
  .scope-grid article:not(.wide),.section-head { break-inside: avoid; }
  .picks { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); }
  .hero h1 { margin: 6px 0; }
  .follow-up { padding: 10px 14px; }
  .follow-up li,.response-notes p,.brief-facts p,.response-notes p:last-child { font-size: 9pt; }
  .brief-facts p:first-child { font-size: 11pt; }
  .chart-grid { display: block; columns: 2; column-gap: 12px; }
  .chart-grid > .chart { margin: 0 0 12px; }
  .bar-row { grid-template-columns: minmax(62px,40%) 1fr auto; }
  .bar-name,.bar-num { font-size: 8pt; }
  .hero-chart { padding-left: 10px; border-color: var(--line); }
  .hero h1 { font-size: 23pt; }
  .hero-chart .donut { width: 42%; }
  .source-note { border: 0; padding: 5px 0; }
  .metrics { border-bottom: 1px solid var(--line); }
  .metrics article { padding: 0 8px; }
  .metrics strong { font-size: 16pt; }
  .metrics span,.legend li,.metrics p { font-size: 8pt; }
  .section-head { break-after: avoid; margin-bottom: 8px; }
  .section-head h2 { font-size: 15pt; }
  .citations a::after { content: attr(href); display: block; color: var(--text); font: 8pt/1.4 var(--mono); }
  .table-wrap { max-height: none; overflow: visible; border: none; }
  table { table-layout: fixed; border-collapse: collapse; }
  th,td,th.tight,td.tight { white-space: normal; width: auto; padding: 4px; font-size: 8pt; overflow-wrap: anywhere; }
  th button { display: none; }
  th[data-print]::after { content: attr(data-print); }
  thead { display: table-header-group; }
  .hero,.metrics,.pick,.boundary,.follow-up,.chart,tr,footer { break-inside: avoid; }
  .scope-grid,.notes { display: block; }
  .chart,.scope-grid article,.note { margin: 6px 0; }
  td .tag { padding: 0; font-size: inherit; }
  .bar-name {
    display: -webkit-box; -webkit-box-orient: vertical; -webkit-line-clamp: 3;
    overflow: hidden; white-space: normal;
  }
  .bar-fill,.response-bar { print-color-adjust: exact; }
}
"""

# Liveness columns carry their own HTTP/TCP status-class colors so confidence
# colors on the row and response-code colors stay independent signals.
CSS += "\n#asset-table .alive-status { font-weight: 650; }"
for _tone, _color in ALIVE_HTML_COLORS.items():
    CSS += f"\n#asset-table .alive-status.alive-{_tone} {{ color: {_color}; }}"
CSS += """
.stats-dim { margin-top: 22px; }
.stats-dim + .stats-dim { border-top: 1px solid var(--line); padding-top: 20px; }
.stats-dim .chart { margin-bottom: 10px; }
.stats-dim .fine { margin: 6px 0 10px; }
#stats > .note { margin: 14px 0; }
#stats > .facts { margin-bottom: 10px; }
.host-products { margin-top: 20px; }
.host-products h3 { margin: 0 0 10px; font-size: 16px; font-weight: 700; }
"""
