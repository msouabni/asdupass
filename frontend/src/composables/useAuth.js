import { ref } from "vue";

// Auth state shared across the app. V0: in-memory only, no localStorage.
export const auth = ref({
  basic: null, // base64 of user:pass
  role: null,
});

export function login(username, password) {
  // Use Unicode-safe base64
  const bytes = new TextEncoder().encode(`${username}:${password}`);
  let bin = "";
  bytes.forEach((b) => (bin += String.fromCharCode(b)));
  auth.value.basic = btoa(bin);
  auth.value.role = username === "parent" ? "parent" : "student";
}

export function logout() {
  auth.value.basic = null;
  auth.value.role = null;
}
