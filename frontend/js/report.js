// report.js - "Performance" page: how the AI works and how well it scored

import { api } from "./api.js";
import { icon } from "./icons.js";
import { $, pct } from "./utils.js";

let loaded = false;

export async function showReport() {
  if (loaded) return;
  const m = await api.metrics();
  $("report").innerHTML = `<div class="report-inner">
    <h2>Model performance</h2>
    <p class="sub">Trained on ${m.total_emails.toLocaleString()} emails from ${m.dataset}
      (${m.spam_emails.toLocaleString()} spam), tested on ${m.test_size.toLocaleString()} emails the models never saw.</p>
    ${pipeline()}
    <div class="cards">${modelCard(m, "Naive Bayes", "Classification")}${modelCard(m, "Logistic Regression", "Regression")}</div>
  </div>`;
  loaded = true;
}

function pipeline() {
  const step = (k, t, d) => `<div class="step"><div class="k">${k}</div><div class="t">${t}</div><div class="d">${d}</div></div>`;
  const arrow = `<div class="pipe-arrow">${icon("arrow")}</div>`;
  return `<div class="pipeline">${[
    step("Input", "New email", "Read from Gmail"),
    step("BFS", "Decode words", "fr33 → free"),
    step("DFS", "Split words", "clickhere → click here"),
    step("Features", "TF-IDF", "Words to numbers"),
    step("Models", "NB + LR", "Spam probability"),
    step("Output", "Verdict", "Spam or safe"),
  ].join(arrow)}</div>`;
}

function modelCard(m, name, role) {
  const r = m[name];
  const [[tn, fp], [fn, tp]] = r.confusion_matrix;
  const metric = (label, v) => `<div class="metric"><span class="name">${label}</span>
    <div class="bar"><span style="width:${pct(v)};background:var(--accent)"></span></div>
    <span class="val">${(v * 100).toFixed(1)}%</span></div>`;
  const cell = (n, label, good) => `<div class="cell ${good ? "good" : "bad"}"><b>${n}</b><span>${label}</span></div>`;
  return `<div class="card">
    <div class="card-head"><h3>${name}</h3><span class="pill">${role}</span></div>
    ${metric("Accuracy", r.accuracy)}${metric("Precision", r.precision)}${metric("Recall", r.recall)}${metric("F1 score", r.f1)}
    <div class="cm-title">Confusion matrix</div>
    <div class="cm">
      <div></div><div class="h">Predicted safe</div><div class="h">Predicted spam</div>
      <div class="h left">Actually safe</div>${cell(tn, "correct", true)}${cell(fp, "false alarm", false)}
      <div class="h left">Actually spam</div>${cell(fn, "missed", false)}${cell(tp, "caught", true)}
    </div>
  </div>`;
}
