// reader.js - The right side: AI analysis + the full email

import { api } from "./api.js";
import { icon } from "./icons.js";
import { state } from "./state.js";
import { $, avatarStyle, esc, initial, pct } from "./utils.js";

export async function openEmail(id) {
  state.openId = id;
  document.querySelectorAll(".row.active").forEach((r) => r.classList.remove("active"));
  document.querySelector(`.row[data-id="${id}"]`)?.classList.add("active");
  $("app").classList.add("reading");
  $("reader").scrollTop = 0;

  // Show the header straight away, then load the full email
  $("reader").innerHTML = `<div class="reader-inner">${header(state.emails.get(id))}
    <div class="message skeleton">${[90, 75, 82, 60, 70].map((w) => `<div class="sk loading-line" style="width:${w}%"></div>`).join("")}</div></div>`;

  const e = await api.email(id);
  if (state.openId !== id) return;              // user already clicked another email
  $("reader").innerHTML = `<div class="reader-inner">${header(e)}${analysis(e)}
    <div class="message"><iframe id="msgFrame" sandbox="allow-same-origin allow-popups allow-popups-to-escape-sandbox"></iframe></div></div>`;

  $("backBtn").onclick = () => $("app").classList.remove("reading");
  $("verdictBar").onclick = () => $("analysis").classList.toggle("collapsed");
  showMessage(e);
}

function header(e) {
  return `<button class="back" id="backBtn">${icon("back")}Back</button>
    <h1 class="mail-subject">${esc(e.subject)}</h1>
    <div class="sender-line">
      <div class="avatar" style="${avatarStyle(e.name)}">${esc(initial(e.name))}</div>
      <div><div class="sender-name">${esc(e.name)}</div><div class="sender-addr">${esc(e.address)}</div></div>
      <div class="date">${esc(e.date)}</div>
    </div>`;
}

function scoreCard(label, p) {
  const colour = p >= 0.5 ? "var(--spam)" : "var(--safe)";
  return `<div class="score"><div class="score-label">${label}</div>
    <div class="score-value">${pct(p)}</div>
    <div class="bar"><span style="width:${pct(p)};background:${colour}"></span></div></div>`;
}

function analysis(e) {
  const agree = e.is_spam === e.gmail_spam;
  const seen = new Set();
  const steps = e.steps.filter((s) => !seen.has(s.before) && seen.add(s.before));
  const stepChips = steps.length
    ? steps.map((s) => `<span class="chip"><b>${s.algorithm}</b><code>${esc(s.before)}</code>
        <span class="arrow">${icon("arrow")}</span><code>${esc(s.after)}</code></span>`).join("")
    : `<span class="none">No disguised or joined-up words in this email</span>`;
  const wordChips = e.is_spam && e.spam_words.length
    ? e.spam_words.map((w) => `<span class="chip word">${esc(w)}</span>`).join("")
    : `<span class="none">None</span>`;

  return `
  <section class="analysis ${e.is_spam ? "spam" : "safe"}" id="analysis">
    <div class="verdict" id="verdictBar">
      <div class="verdict-icon">${icon(e.is_spam ? "shieldX" : "shieldCheck")}</div>
      <div><div class="verdict-title">${e.is_spam ? "Spam detected" : "Looks safe"}</div>
        <div class="verdict-sub">AI analysis · ${pct(e.confidence)} confident</div></div>
      <span class="toggle">Details${icon("chevron")}</span>
    </div>
    <div class="analysis-body">
      <div class="scores">
        ${scoreCard("Naive Bayes · spam probability", e.naive_bayes)}
        ${scoreCard("Logistic Regression · spam probability", e.logistic_regression)}
        <div class="score"><div class="score-label">Gmail's own filter</div>
          <div class="score-value">${e.gmail_spam ? "Spam folder" : "Inbox"}</div>
          <div class="score-note ${agree ? "agree" : "differ"}">${agree ? "Agrees with our AI" : "Our AI decided differently"}</div></div>
      </div>
      <div><div class="block-title">Text cleaning with search algorithms</div><div class="chips">${stepChips}</div></div>
      <div><div class="block-title">Words that signalled spam</div><div class="chips">${wordChips}</div></div>
    </div>
  </section>`;
}

// The email is shown in a sandboxed frame: its own styles can't break our page
// and any scripts inside it are blocked
function showMessage(e) {
  const frame = $("msgFrame");
  const base = `<!DOCTYPE html><base target="_blank"><style>
    html,body{margin:0;padding:0;font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
      font-size:14px;line-height:1.6;color:#1f2430;word-wrap:break-word;overflow-x:auto}
    img{max-width:100%;height:auto} a{color:#4f46e5} pre{white-space:pre-wrap;font:inherit;margin:0}</style>`;
  frame.srcdoc = base + (e.html?.trim() ? e.html : `<pre>${esc(e.text || "(This email has no text)")}</pre>`);

  const fit = () => {
    try {
      const body = frame.contentDocument.body;
      frame.style.height = Math.max(body.scrollHeight, body.offsetHeight) + 24 + "px";
    } catch (_) { /* ignore */ }
  };
  frame.onload = () => { fit(); [300, 1000, 2500].forEach((t) => setTimeout(fit, t)); };
}
