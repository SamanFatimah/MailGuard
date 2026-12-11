// email-list.js - The middle column. New emails are INSERTED - nothing is redrawn.

import { icon } from "./icons.js";
import { openEmail } from "./reader.js";
import { VIEWS, matches, state } from "./state.js";
import { $, avatarStyle, esc, initial, shortDate } from "./utils.js";

const verdictTag = (e) => e.is_spam
  ? `<span class="tag spam">${icon("x")}Spam</span>`
  : `<span class="tag safe">${icon("check")}Safe</span>`;

function makeRow(e, animate) {
  const row = document.createElement("div");
  row.className = "row" + (animate ? " new" : "") + (matches(e) ? "" : " hidden");
  row.dataset.id = e.id;
  row.innerHTML = `
    <div class="avatar" style="${avatarStyle(e.name)}">${esc(initial(e.name))}</div>
    <div class="row-main">
      <div class="row-top"><span class="from">${esc(e.name)}</span><span class="date">${shortDate(e.ts)}</span></div>
      <div class="subject">${esc(e.subject)}</div>
      <div class="row-bottom"><span class="snippet">${esc(e.snippet)}</span>${verdictTag(e)}</div>
    </div>`;
  row.onclick = () => openEmail(e.id);
  return row;
}

// Put the email in the right place (newest first) without touching other rows
export function insertRow(e, animate) {
  const rows = $("rows");
  let before = null;
  for (const r of rows.querySelectorAll(".row[data-id]")) {
    if (state.emails.get(+r.dataset.id).ts < e.ts) { before = r; break; }
  }
  rows.insertBefore(makeRow(e, animate), before || $("empty"));
}

// Menu or search changed -> just show/hide rows
export function applyFilter() {
  for (const r of $("rows").querySelectorAll(".row[data-id]")) {
    r.classList.toggle("hidden", !matches(state.emails.get(+r.dataset.id)));
  }
  updateCounts();
}

export function updateCounts() {
  const all = [...state.emails.values()];
  for (const [key, view] of Object.entries(VIEWS)) {
    document.querySelector(`[data-count="${key}"]`).textContent = all.filter(view.test).length || "";
  }
  const visible = all.filter(matches).length;
  $("viewTitle").textContent = VIEWS[state.view].title;
  $("viewCount").textContent = all.length ? visible : "";
  $("empty").hidden = !(all.length && !visible);
  $("skeleton").hidden = all.length > 0;
  $("foot").hidden = !(state.older > 0);
}

// Grey placeholder rows while the first emails load
export function showSkeleton() {
  $("skeleton").innerHTML = Array.from({ length: 7 }, () => `
    <div class="row skeleton">
      <div class="avatar sk"></div>
      <div class="row-main">
        <div class="sk" style="height:12px;width:45%;margin:4px 0 8px"></div>
        <div class="sk" style="height:11px;width:80%;margin-bottom:6px"></div>
        <div class="sk" style="height:10px;width:65%"></div>
      </div>
    </div>`).join("");
}
