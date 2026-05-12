import { apiFetch } from './api.js';

const POLL_INTERVAL = 15000;

const KIND_ICON = {
  swap_received:    '📩',
  swap_accepted:    '✅',
  swap_rejected:    '❌',
  swap_completed:   '🎉',
  review_received:  '⭐',
  message_received: '💬',
};

function timeAgo(iso) {
  const diff  = Date.now() - new Date(iso).getTime();
  const mins  = Math.floor(diff / 60000);
  const hours = Math.floor(diff / 3600000);
  const days  = Math.floor(diff / 86400000);
  if (mins  < 1)  return 'just now';
  if (mins  < 60) return `${mins}m ago`;
  if (hours < 24) return `${hours}h ago`;
  return `${days}d ago`;
}

function renderList(notifs) {
  if (!notifs.length) return `<div class="notif-empty">You're all caught up 🎉</div>`;
  return notifs.map(n => `
    <a class="notif-item ${n.is_read ? '' : 'notif-item--unread'}" href="${n.link || '#'}" data-id="${n.id}">
      <span class="notif-icon">${KIND_ICON[n.kind] || '🔔'}</span>
      <div class="notif-body">
        <div class="notif-title">${n.title}</div>
        ${n.body ? `<div class="notif-sub">${n.body}</div>` : ''}
        <div class="notif-time">${timeAgo(n.created_at)}</div>
      </div>
      ${!n.is_read ? '<span class="notif-dot-sm"></span>' : ''}
    </a>`).join('');
}

export function initNotifications() {
  const actions = document.getElementById('navbar-actions');
  if (!actions) return;

  const bell = document.createElement('div');
  bell.className = 'notif-bell-wrap';
  bell.id = 'notif-bell-wrap';
  bell.innerHTML = `
    <button class="notif-bell-btn" id="notif-bell-btn" aria-label="Notifications">
      <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/>
        <path d="M13.73 21a2 2 0 0 1-3.46 0"/>
      </svg>
      <span class="notif-count" id="notif-count" style="display:none">0</span>
    </button>
    <div class="notif-dropdown" id="notif-dropdown">
      <div class="notif-dropdown-head">
        <span class="notif-dropdown-title">Notifications</span>
        <button class="notif-mark-all" id="notif-mark-all">Mark all read</button>
      </div>
      <div class="notif-list" id="notif-list"><div class="notif-empty">Loading…</div></div>
    </div>`;

  actions.insertBefore(bell, actions.firstChild);

  document.getElementById('notif-bell-btn').addEventListener('click', e => {
    e.stopPropagation();
    const dd = document.getElementById('notif-dropdown');
    const isOpen = dd.classList.toggle('open');
    if (isOpen) fetchAndRender();
    document.getElementById('nav-dropdown')?.classList.remove('open');
  });

  document.addEventListener('click', e => {
    if (!e.target.closest('#notif-bell-wrap'))
      document.getElementById('notif-dropdown')?.classList.remove('open');
  });

  document.getElementById('notif-mark-all').addEventListener('click', async e => {
    e.stopPropagation();
    await apiFetch('/notifications/read-all/', { method: 'POST' });
    fetchAndRender();
  });

  document.getElementById('notif-list').addEventListener('click', async e => {
    const item = e.target.closest('.notif-item');
    if (item?.dataset.id)
      await apiFetch(`/notifications/${item.dataset.id}/read/`, { method: 'POST' }).catch(() => {});
  });

  fetchAndRender();
  setInterval(fetchAndRender, POLL_INTERVAL);
}

async function fetchAndRender() {
  try {
    const notifs = await apiFetch('/notifications/');
    const unread = notifs.filter(n => !n.is_read).length;
    const countEl = document.getElementById('notif-count');
    if (countEl) { countEl.textContent = unread > 9 ? '9+' : unread; countEl.style.display = unread ? 'flex' : 'none'; }
    const listEl = document.getElementById('notif-list');
    if (listEl) listEl.innerHTML = renderList(notifs);
    document.getElementById('notif-bell-btn')?.classList.toggle('notif-bell-btn--active', unread > 0);
  } catch { /* silent */ }
}
