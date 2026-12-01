const BASE = import.meta.env.VITE_API_URL || "";

async function request(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed (${res.status})`);
  }
  return res.status === 204 ? null : res.json();
}

export const createReview = (body) =>
  request("/api/reviews", { method: "POST", body: JSON.stringify(body) });
export const listReviews = () => request("/api/reviews");
export const getReview = (id) => request(`/api/reviews/${id}`);
export const deleteReview = (id) => request(`/api/reviews/${id}`, { method: "DELETE" });
