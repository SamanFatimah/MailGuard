// api.js - Every call the frontend makes to the Flask backend

const getJSON = async (url, options) => (await fetch(url, options)).json();

export const api = {
  newEmails: (sinceId) => getJSON(`/api/emails?since=${sinceId}`),
  email: (id) => getJSON(`/api/emails/${id}`),
  loadMore: () => getJSON("/api/emails/load-more", { method: "POST" }),
  metrics: () => getJSON("/api/model/metrics"),
};
