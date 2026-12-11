// state.js - What the page currently knows and shows

export const state = {
  emails: new Map(),   // id -> email summary
  lastId: 0,           // highest email id received (ask the server only for newer ones)
  view: "inbox",       // current menu item
  query: "",           // search box text
  openId: null,        // email open in the reading pane
  live: false,         // true after the first load -> new emails fade in
  newestTs: 0,         // time of the newest email (for "new email" notifications)
  older: 0,            // older emails still on Gmail
};

// Menu items and which emails each one shows
export const VIEWS = {
  inbox:  { title: "Inbox",              test: (e) => !e.gmail_spam },
  gspam:  { title: "Gmail spam",         test: (e) => e.gmail_spam },
  aispam: { title: "Spam (AI)",          test: (e) => e.is_spam },
  aisafe: { title: "Safe (AI)",          test: (e) => !e.is_spam },
  differ: { title: "Differs from Gmail", test: (e) => e.is_spam !== e.gmail_spam },
};

export function matches(e) {
  if (!VIEWS[state.view].test(e)) return false;
  if (!state.query) return true;
  return `${e.name} ${e.address} ${e.subject} ${e.snippet}`.toLowerCase().includes(state.query);
}
