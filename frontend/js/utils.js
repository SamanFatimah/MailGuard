// utils.js - Small helper functions used everywhere

export const $ = (id) => document.getElementById(id);

// Escape text before putting it into HTML (emails can contain anything)
export const esc = (s) => String(s ?? "").replace(/[&<>"']/g,
  (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

export const pct = (x) => Math.round(x * 100) + "%";

// Same sender -> same avatar colour
export function avatarStyle(name) {
  let h = 0;
  for (const c of name) h = (h * 31 + c.charCodeAt(0)) % 360;
  return `background:hsl(${h} 60% 93%);color:hsl(${h} 45% 35%)`;
}

export const initial = (name) => (name.replace(/[^A-Za-z0-9]/g, "")[0] || "?").toUpperCase();

// Today -> "15:04", this year -> "11 Dec", older -> "11/12/2025"
export function shortDate(ts) {
  if (!ts) return "";
  const d = new Date(ts * 1000), now = new Date();
  if (d.toDateString() === now.toDateString()) return d.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  if (d.getFullYear() === now.getFullYear()) return d.toLocaleDateString([], { day: "numeric", month: "short" });
  return d.toLocaleDateString();
}
