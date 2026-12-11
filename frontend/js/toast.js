// toast.js - Small "New email" notification in the corner

import { openEmail } from "./reader.js";
import { $, esc } from "./utils.js";

let timer;

export function notifyNewMail(emails) {
  const e = emails[emails.length - 1];
  const t = $("toast");
  t.innerHTML = `<span class="tdot ${e.is_spam ? "spam" : "safe"}"></span>
    <div><b>${emails.length > 1 ? emails.length + " new emails" : "New email from " + esc(e.name)}</b>
    <small>${esc(e.subject)} · ${e.is_spam ? "Spam" : "Safe"}</small></div>`;
  t.onclick = () => { openEmail(e.id); t.classList.remove("show"); };
  t.classList.add("show");
  clearTimeout(timer);
  timer = setTimeout(() => t.classList.remove("show"), 5000);
}
