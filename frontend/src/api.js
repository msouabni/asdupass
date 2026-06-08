// API client. Auth is HTTP Basic in V0; the credentials are kept in memory only.

import { auth } from "./composables/useAuth.js";

const BASE = "";

async function request(path, { method = "GET", body, headers = {} } = {}) {
  const h = { ...headers };
  if (body && !(body instanceof FormData)) {
    h["Content-Type"] = "application/json";
  }
  if (auth.value.basic) {
    h["Authorization"] = `Basic ${auth.value.basic}`;
  }
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: h,
    body: body instanceof FormData ? body : body ? JSON.stringify(body) : undefined,
  });
  if (res.status === 401) {
    auth.value.basic = null;
    auth.value.role = null;
    throw new Error("Unauthorized");
  }
  if (!res.ok) {
    let detail = `${res.status}`;
    try {
      const j = await res.json();
      detail = j.detail || detail;
    } catch {
      /* noop */
    }
    throw new Error(detail);
  }
  if (res.status === 204) return null;
  const ct = res.headers.get("content-type") || "";
  if (ct.includes("application/json")) return res.json();
  return res.text();
}

export const api = {
  // meta
  whoami: () => request("/me"),
  health: () => request("/health"),

  // catalog
  subjects: () => request("/api/subjects"),
  createSubject: (s) => request("/api/subjects", { method: "POST", body: s }),
  deleteSubject: (id) => request(`/api/subjects/${id}`, { method: "DELETE" }),

  courses: () => request("/api/courses"),
  createCourse: (c) => request("/api/courses", { method: "POST", body: c }),
  deleteCourse: (id) => request(`/api/courses/${id}`, { method: "DELETE" }),

  events: () => request("/api/events"),
  createEvent: (e) => request("/api/events", { method: "POST", body: e }),
  deleteEvent: (id) => request(`/api/events/${id}`, { method: "DELETE" }),

  // students
  students: () => request("/api/students"),
  student: (id) => request(`/api/students/${id}`),

  // constraints
  constraints: () => request("/api/constraints"),
  createConstraint: (c) => request("/api/constraints", { method: "POST", body: c }),
  deleteConstraint: (id) => request(`/api/constraints/${id}`, { method: "DELETE" }),
  toggleConstraint: (id, active) =>
    request(`/api/constraints/${id}?active=${active}`, { method: "PATCH" }),

  // sessions
  sessions: (student_id, from, to) => {
    const params = new URLSearchParams({ student_id });
    if (from) params.set("from_date", from);
    if (to) params.set("to_date", to);
    return request(`/api/sessions?${params}`);
  },
  todaySessions: (student_id) =>
    request(`/api/sessions/today?${new URLSearchParams({ student_id })}`),
  logSession: (id, payload) =>
    request(`/api/sessions/${id}/log`, { method: "POST", body: payload }),

  // plan
  generatePlan: (req) => request("/api/plan/generate", { method: "POST", body: req }),

  // observability
  dashboard: (student_id, weeks = 4) =>
    request(`/api/observability/dashboard?${new URLSearchParams({ student_id, weeks })}`),

  // admin
  seed: () => request("/api/admin/seed", { method: "POST" }),
  ingestCsv: (file) => {
    const fd = new FormData();
    fd.append("file", file);
    return request("/api/admin/ingest/csv", { method: "POST", body: fd });
  },
};
