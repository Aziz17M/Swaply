const BASE_URL = 'http://127.0.0.1:8000/api';

const Auth = {
  getAccess:  () => localStorage.getItem('access_token'),
  getRefresh: () => localStorage.getItem('refresh_token'),
  setTokens(access, refresh) {
    localStorage.setItem('access_token', access);
    if (refresh) localStorage.setItem('refresh_token', refresh);
  },
  clear() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('username');
  },
  isLoggedIn: () => !!localStorage.getItem('access_token'),
};

function redirectToLogin() {
  Auth.clear();
  window.location.href = 'login.html';
}

async function refreshAccessToken() {
  const refresh = Auth.getRefresh();
  if (!refresh) return false;
  const res = await fetch(`${BASE_URL}/auth/token/refresh/`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ refresh }),
  });
  if (!res.ok) return false;
  const data = await res.json();
  Auth.setTokens(data.access, data.refresh ?? null);
  return true;
}

async function apiFetch(url, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...options.headers };
  if (Auth.isLoggedIn()) headers['Authorization'] = `Bearer ${Auth.getAccess()}`;

  let res = await fetch(`${BASE_URL}${url}`, { ...options, headers });

  if (res.status === 401) {
    const refreshed = await refreshAccessToken();
    if (!refreshed) { redirectToLogin(); return; }
    headers['Authorization'] = `Bearer ${Auth.getAccess()}`;
    res = await fetch(`${BASE_URL}${url}`, { ...options, headers });
    if (res.status === 401) { redirectToLogin(); return; }
  }

  if (res.status === 204) return null;
  const json = await res.json();
  if (!res.ok) throw Object.assign(new Error('API error'), { status: res.status, data: json });
  return json;
}

async function login(username, password) {
  const data = await apiFetch('/auth/login/', { method: 'POST', body: JSON.stringify({ username, password }) });
  Auth.setTokens(data.access, data.refresh);
  localStorage.setItem('username', username);
  return data;
}

async function register(payload) {
  const data = await apiFetch('/auth/register/', { method: 'POST', body: JSON.stringify(payload) });
  Auth.setTokens(data.access, data.refresh);
  localStorage.setItem('username', payload.username);
  return data;
}

async function logout() {
  const refresh = Auth.getRefresh();
  if (refresh) {
    try { await apiFetch('/auth/logout/', { method: 'POST', body: JSON.stringify({ refresh }) }); } catch (_) {}
  }
  Auth.clear();
  localStorage.removeItem('username');
  window.location.href = 'login.html';
}

async function getMe()          { return apiFetch('/auth/me/'); }
async function updateMe(payload){ return apiFetch('/auth/me/', { method: 'PATCH', body: JSON.stringify(payload) }); }

export { apiFetch, login, register, logout, getMe, updateMe, Auth };
