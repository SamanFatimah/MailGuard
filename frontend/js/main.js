// main.js - Starts the page: menu, search, and checking for new emails

import { api } from "./api.js";
import { applyFilter, insertRow, showSkeleton, updateCounts } from "./email-list.js";
import { renderStaticIcons } from "./icons.js";
import { showReport } from "./report.js";
import { state } from "./state.js";
import { notifyNewMail } from "./toast.js";
import { $ } from "./utils.js";

const CHECK_EVERY_MS = 3000;

// Ask the backend for emails we don't have yet, and add only those
async function checkForNewEmails() {
  try {
    const data = await api.newEmails(state.lastId);
    showConnection(data);
    state.older = data.older || 0;

    const arrivedNow = [];
    for (const e of data.emails) {
      state.emails.set(e.id, e);
      state.lastId = Math.max(state.lastId, e.id);
      insertRow(e, state.live);                         // fade in only after the first load
      if (state.live && e.ts > state.newestTs) arrivedNow.push(e);
    }
    for (const e of data.emails) state.newestTs = Math.max(state.newestTs, e.ts);
    if (arrivedNow.length) notifyNewMail(arrivedNow);
    if (data.ready) state.live = true;
    updateCounts();
  } catch (err) {
    $("status").className = "status error";
  } finally {
    setTimeout(checkForNewEmails, CHECK_EVERY_MS);
  }
}

function showConnection(data) {
  $("banner").textContent = data.error ? "Could not connect to Gmail: " + data.error : "";
  $("banner").classList.toggle("show", !!data.error);
  $("status").className = "status " + (data.error ? "error" : data.ready ? "live" : "");
  $("account").textContent = data.account || "Not connected";
}

function setupMenu() {
  document.querySelectorAll(".nav-item").forEach((btn) => btn.onclick = () => {
    document.querySelectorAll(".nav-item").forEach((b) => b.classList.toggle("active", b === btn));
    const isReport = btn.dataset.view === "report";
    $("app").classList.toggle("report-mode", isReport);
    if (isReport) return showReport();             // the mail list keeps its last view
    state.view = btn.dataset.view;
    $("app").classList.remove("reading");
    applyFilter();
  });
}

function setupSearch() {
  $("search").oninput = (e) => { state.query = e.target.value.trim().toLowerCase(); applyFilter(); };
}

function setupLoadMore() {
  const button = $("loadMore");
  button.onclick = async () => {
    button.disabled = true;
    button.textContent = "Loading…";
    await api.loadMore();
    setTimeout(() => { button.disabled = false; button.textContent = "Load older emails"; }, 4000);
  };
}

renderStaticIcons();
setupMenu();
setupSearch();
setupLoadMore();
showSkeleton();
checkForNewEmails();
