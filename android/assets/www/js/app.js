const STORAGE_KEY = 'spamblock_sa';
let saDB = { safe_whitelist: {}, exact_spam: {} };
let allContacts = [];
let activeSafeCat = null;
let state = {
  level: 'Max',
  blacklist: [],
  customSafe: {},
  fishy: [],
  rules: { blockHidden: true, blockForeign: false, contactsOnly: false, voip087: true, jhb010: false, cidStyle: 'full', afterCall: true }
};

function normalizeSA(raw) {
  if (!raw) return '';
  const hasStar = String(raw).trim().endsWith('*');
  let d = String(raw).replace(/^tel:/i, '').replace(/[^0-9+]/g, '');
  if (d.startsWith('0027')) d = '+27' + d.slice(4);
  else if (d.startsWith('27') && d.length >= 11) d = '+' + d;
  else if (d.startsWith('0') && d.length >= 9) d = '+27' + d.slice(1);
  return hasStar && d ? d + '*' : d;
}

function loadState() {
  try {
    const s = JSON.parse(localStorage.getItem(STORAGE_KEY) || 'null');
    if (s && typeof s === 'object') {
      state = { ...state, ...s, rules: { ...state.rules, ...(s.rules || {}) } };
      state.blacklist = Array.isArray(state.blacklist) ? state.blacklist : [];
      state.customSafe = (state.customSafe && typeof state.customSafe === 'object') ? state.customSafe : {};
      state.fishy = Array.isArray(state.fishy) ? state.fishy : [];
    }
  } catch (e) {}
}

function syncToAndroid() {
  if (!window.AndroidBridge || !AndroidBridge.syncLists) return;
  const safeSet = new Set([...Object.keys(saDB.safe_whitelist || {}), ...Object.keys(state.customSafe || {})].map(normalizeSA).filter(Boolean));
  const spamSet = new Set([...Object.keys(saDB.exact_spam || {}), ...state.blacklist.map(x => typeof x === 'string' ? x : x.num)].map(normalizeSA).filter(Boolean));
  AndroidBridge.syncLists(JSON.stringify([...safeSet]), JSON.stringify([...spamSet]), JSON.stringify({ ...state.rules, level: state.level || 'Max' }));
}

function saveState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
  syncToAndroid();
}

function nav(pageKey, btnEl) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav button').forEach(b => b.classList.remove('active'));
  const target = document.getElementById('page-' + pageKey);
  if (target) target.classList.add('active');
  if (btnEl) btnEl.classList.add('active');
  renderLists();
}

function setLevel(lvl) { state.level = lvl; saveState(); updateStatsUI(); }
function toggleRule(key, checked) { state.rules[key] = !!checked; saveState(); }
function setCidStyle(style) { state.rules.cidStyle = style || 'full'; saveState(); }

function syncDatabase() {
  const st = document.getElementById('db-status');
  if (st) st.textContent = 'SA Spam DB: Synced (' + (Object.keys(saDB.exact_spam || {}).length + state.blacklist.length) + ' rules)';
  saveState();
  const modal = document.getElementById('update-modal');
  if (modal) modal.classList.add('show');
}

function previewOverlay() {
  if (window.AndroidBridge && AndroidBridge.requestOverlay) AndroidBridge.requestOverlay();
  alert('SpamBlockSA Full-Screen Alert Active\nExample: +27 11 285 8000 (Auto-rejected)');
}

function flagFishyCaller(raw) {
  const num = normalizeSA(raw);
  if (!num) return;
  if (!state.fishy.includes(num)) state.fishy.push(num);
  saveState();
  renderFishy();
}

function resolveFishy(num, action) {
  state.fishy = state.fishy.filter(x => x !== num);
  if (action === 'block') state.blacklist.unshift({ num, label: 'Flagged Spam' });
  else if (action === 'safe') state.customSafe[num] = { name: 'Verified Caller', cat: 'Trusted Companies' };
  saveState(); renderFishy(); renderLists();
}

function renderFishy() {
  const box = document.getElementById('fishy-list');
  if (!box) return;
  if (!state.fishy.length) { box.innerHTML = 'No suspicious unknown callers flagged yet.'; return; }
  box.innerHTML = state.fishy.map(num =>
    `<div class="row" style="border-top:1px solid rgba(255,255,255,0.06);"><b>${num}</b>` +
    `<div style="display:flex;gap:6px;"><button class="btn-sm" style="background:#E05263;color:#fff;" onclick="resolveFishy('${num}','block')">Block</button>` +
    `<button class="btn-sm" onclick="resolveFishy('${num}','safe')">Safe</button></div></div>`
  ).join('');
}

function addBlacklist() {
  const numEl = document.getElementById('bl-num'), nameEl = document.getElementById('bl-name'), extEl = document.getElementById('bl-ext');
  let num = normalizeSA(numEl && numEl.value);
  if (!num) return;
  if (extEl && extEl.checked && num.length >= 9 && !num.endsWith('*')) num = num.slice(0, -3) + '*';
  const label = (nameEl && nameEl.value.trim()) || (num.endsWith('*') ? 'PBX Extension Range' : 'User Blocked');
  if (!state.blacklist.some(x => (typeof x === 'string' ? x : x.num) === num)) state.blacklist.unshift({ num, label });
  if (numEl) numEl.value = ''; if (nameEl) nameEl.value = '';
  saveState(); renderLists();
}

function removeCustomSpam(num) {
  state.blacklist = state.blacklist.filter(x => (typeof x === 'string' ? x : x.num) !== num);
  saveState(); renderLists();
}

function dbLabel(val, fallback) {
  if (!val) return fallback;
  if (typeof val === 'string') return val;
  if (typeof val === 'object') return val.name || val.label || val.dept || val.tag || val.category || Object.values(val).find(x => typeof x === 'string') || fallback;
  return String(val);
}

function getSafeEntry(val) {
  if (val && typeof val === 'object' && (val.name || val.cat)) return { name: dbLabel(val, 'Trusted'), cat: safeCatOf(val, 'Family and Friends') };
  return typeof val === 'string' ? { name: val, cat: 'Government' } : (val || { name: 'Trusted', cat: 'Miscellaneous' });
}

// Maps DB metadata (dept / cat / tag) onto the 6 Safe List folders.
function safeCatOf(val, fallback) {
  const raw = (val && typeof val === 'object') ? (val.cat || val.dept || val.tag || '') : String(val || '');
  const s = String(raw).toLowerCase();
  if (s.includes('work') || s.includes('school') || s.includes('employer')) return 'Work';
  if (s.includes('trust') || s.includes('compan')) return 'Trusted Companies';
  if (s.includes('family')) return 'Family and Friends';
  if (s.includes('relativ')) return 'Relatives';
  if (s.includes('misc')) return 'Miscellaneous';
  if (s.includes('gov') || s.includes('municip') || s.includes('verified')) return 'Government';
  return fallback || 'Government';
}

function addCustomSafe(rawNum, rawName) {
  const numEl = document.getElementById('safe-num'), nameEl = document.getElementById('safe-name'), catEl = document.getElementById('safe-cat');
  const num = normalizeSA(rawNum || (numEl && numEl.value));
  const name = (rawName || (nameEl && nameEl.value) || 'Trusted Contact').trim();
  const cat = (catEl && catEl.value) || 'Family and Friends';
  if (!num) return;
  state.customSafe[num] = { name, cat };
  if (!rawNum && numEl) numEl.value = '';
  if (!rawName && nameEl) nameEl.value = '';
  activeSafeCat = cat; saveState(); renderLists();
}

function removeCustomSafe(num) { delete state.customSafe[num]; saveState(); renderLists(); }
function pickPhoneContact() {
  if (window.AndroidBridge && AndroidBridge.pickContact) AndroidBridge.pickContact();
  else alert('Contact picker works inside the Android APK.');
}
function onContactPicked(name, num) { addCustomSafe(num, name || 'Contact'); }

function openMultiPicker() {
  const box = document.getElementById('multi-picker-box');
  if (!box) return;
  box.style.display = 'block';
  try { allContacts = window.AndroidBridge && AndroidBridge.getAllContacts ? JSON.parse(AndroidBridge.getAllContacts() || '[]') : []; } catch (e) { allContacts = []; }
  filterMultiContacts();
}

function filterMultiContacts() {
  const list = document.getElementById('multi-contact-list');
  if (!list) return;
  const q = ((document.getElementById('multi-filter') || {}).value || '').toLowerCase();
  const rows = allContacts.filter(c => c && c.num && (!q || String(c.name || '').toLowerCase().includes(q) || String(c.num).includes(q)));
  list.innerHTML = rows.slice(0, 100).map(c =>
    `<label class="row" style="padding:6px 0;"><span>${c.name || 'Unknown'} (${c.num})</span>` +
    `<input type="checkbox" class="mc-chk" style="width:20px;height:20px;" data-num="${c.num}" data-name="${String(c.name || 'Contact').replace(/"/g, '&quot;')}" /></label>`
  ).join('') || '<div style="color:var(--muted);padding:8px 0;">No device contacts loaded.</div>';
}

function saveMultiContacts() {
  const cat = (document.getElementById('safe-cat') || {}).value || 'Family and Friends';
  document.querySelectorAll('.mc-chk:checked').forEach(chk => {
    const num = normalizeSA(chk.getAttribute('data-num'));
    if (num) state.customSafe[num] = { name: chk.getAttribute('data-name') || 'Contact', cat };
  });
  const box = document.getElementById('multi-picker-box');
  if (box) box.style.display = 'none';
  activeSafeCat = cat; saveState(); renderLists();
}

function setSafeCatFilter(cat) { activeSafeCat = cat; renderLists(); }

function renderLists() {
  const blEl = document.getElementById('blacklist-items');
  if (blEl) {
    const userRows = state.blacklist.map(x => typeof x === 'string' ? { num: x, label: 'User Blocked' } : { num: x.num, label: dbLabel(x.label, 'User Blocked') });
    const dbRows = Object.entries(saDB.exact_spam || {}).slice(0, 50).map(([num, raw]) => ({ num, label: dbLabel(raw, 'Known SA Spam'), db: true }));
    blEl.innerHTML = [...userRows, ...dbRows].map(r =>
      `<div class="card row" style="margin:8px 16px;"><div><div style="font-weight:700;">${r.num}</div><div style="font-size:0.78rem;color:var(--muted);">${r.label}</div></div>` +
      (r.db ? `<span style="font-size:0.72rem;color:var(--marigold);">SA DB</span>` : `<button class="btn-sm" style="background:#E05263;color:#fff;" onclick="removeCustomSpam('${r.num}')">Remove</button>`) + `</div>`
    ).join('') || '<div class="card" style="color:var(--muted);">No blocked numbers yet.</div>';
  }

  const allSafe = [
    ...Object.entries(state.customSafe || {}).map(([num, v]) => ({ num, ...getSafeEntry(v), user: true })),
    ...Object.entries(saDB.safe_whitelist || {}).map(([num, v]) => ({ num, name: dbLabel(v, 'SA Essential'), cat: safeCatOf(v, 'Government'), user: false }))
  ];
  const totEl = document.getElementById('safe-total');
  if (totEl) totEl.textContent = String(allSafe.length);

  const grpEl = document.getElementById('safe-groups');
  if (grpEl) {
    const cats = ['Government', 'Trusted Companies', 'Work', 'Family and Friends', 'Relatives', 'Miscellaneous'];
    grpEl.innerHTML = cats.map(c => {
      const cnt = allSafe.filter(x => x.cat === c).length;
      const active = activeSafeCat === c;
      const shortName = c === 'Trusted Companies' ? 'Trusted' : (c === 'Family and Friends' ? 'Family' : (c === 'Miscellaneous' ? 'Misc' : c));
      return `<button class="btn-sm" style="border-radius:10px;padding:10px 4px;background:${active ? '#E3A419' : '#282C44'};color:${active ? '#171928' : '#F4F5F8'};" onclick="setSafeCatFilter('${c}')">📁 ${shortName} (${cnt})</button>`;
    }).join('');
  }

  const sfEl = document.getElementById('safelist-items');
  if (sfEl) {
    const q = ((document.getElementById('safe-search') || {}).value || '').trim().toLowerCase();
    if (!activeSafeCat && !q) {
      sfEl.innerHTML = '';
      return;
    }
    const title = q ? `Search results for "${q}"` : `📁 ${activeSafeCat}`;
    const filtered = allSafe.filter(r => (!activeSafeCat || r.cat === activeSafeCat) && (!q || r.num.includes(q) || String(r.name).toLowerCase().includes(q)));
    const header = `<div class="card row" style="margin:8px 16px;background:#171928;border:1px solid #E3A419;"><span style="font-weight:700;color:#E3A419;">${title} (${filtered.length})</span><button class="btn-sm" onclick="closeSafeFolder()">✕ Close Folder</button></div>`;
    sfEl.innerHTML = header + (filtered.slice(0, 120).map(r =>
      `<div class="card row" style="margin:8px 16px;"><div><div style="font-weight:700;">${r.name}</div><div style="font-size:0.78rem;color:var(--muted);">${r.num} • ${r.cat}</div></div>` +
      (r.user ? `<button class="btn-sm" style="background:#3B4060;color:#fff;" onclick="removeCustomSafe('${r.num}')">Remove</button>` : `<span style="font-size:0.72rem;color:#22C55E;">Verified</span>`) + `</div>`
    ).join('') || '<div class="card" style="color:var(--muted);">No numbers in this folder yet.</div>');
  }
}

function closeSafeFolder() {
  activeSafeCat = null;
  const s = document.getElementById('safe-search');
  if (s) s.value = '';
  renderLists();
}

function exportBackup() {
  const json = JSON.stringify(state, null, 2);
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(json).then(() => alert('Backup JSON copied!')).catch(() => prompt('Copy JSON:', json));
  } else prompt('Copy JSON:', json);
}

function importBackup() {
  const raw = prompt('Paste SpamBlockSA backup JSON:');
  if (!raw) return;
  try {
    const parsed = JSON.parse(raw);
    if (parsed && typeof parsed === 'object') {
      state = { ...state, ...parsed, rules: { ...state.rules, ...(parsed.rules || {}) } };
      saveState(); renderLists(); updateStatsUI(); alert('Backup restored!');
    }
  } catch (e) { alert('Invalid JSON backup.'); }
}

function updateStatsUI() {
  const isMax = state.level !== 'Off';
  const bOff = document.getElementById('btn-Off'), bMax = document.getElementById('btn-Max');
  if (bOff) bOff.classList.toggle('active', !isMax);
  if (bMax) bMax.classList.toggle('active', isMax);
  const activeRole = window.AndroidBridge && AndroidBridge.isScreeningActive ? AndroidBridge.isScreeningActive() : true;
  const lbl = document.getElementById('level-label'), desc = document.getElementById('level-desc');
  if (lbl) lbl.textContent = !isMax ? 'Off' : (activeRole ? 'Max Active' : 'Role Needed');
  if (desc) desc.textContent = !isMax ? 'Call blocking paused' : (activeRole ? 'Blocking known SA spammers & Blacklist' : 'Set SpamBlockSA as Default Caller ID & Spam app');
  const map = { 'sw-hidden': 'blockHidden', 'sw-foreign': 'blockForeign', 'sw-contacts': 'contactsOnly', 'sw-aftercall': 'afterCall' };
  Object.entries(map).forEach(([id, key]) => { const el = document.getElementById(id); if (el) el.checked = !!state.rules[key]; });
  if (window.AndroidBridge && AndroidBridge.getLastBlocked) {
    const [last, cntStr] = String(AndroidBridge.getLastBlocked() || '|0').split('#');
    const cnt = parseInt(cntStr || '0', 10) || 0;
    const cEl = document.getElementById('stat-blocked'); if (cEl) cEl.textContent = String(cnt);
    const sEl = document.getElementById('stat-saved'); if (sEl) sEl.textContent = (cnt * 2) + 'm';
    if (last && last.includes('|')) {
      const [num, reason] = last.split('|');
      const lc = document.getElementById('last-caller'), ln = document.getElementById('last-num'), lt = document.getElementById('last-time');
      if (lc) lc.textContent = reason; if (ln) ln.textContent = num + ' • Auto-rejected'; if (lt) lt.textContent = 'Blocked';
    }
  }
}

function onNativeResume() { syncToAndroid(); updateStatsUI(); }

function loadDB() {
  return new Promise(function (resolve) {
    const url = 'data/sa_spam_db.json';
    let settled = false;
    const done = function (txt) {
      if (settled) return;
      settled = true;
      try { const d = JSON.parse(txt); if (d && d.safe_whitelist) saDB = d; } catch (e) {}
      resolve();
    };
    const fallback = function () {
      try { if (typeof fetch === 'function') { fetch(url).then(r => r.text()).then(done).catch(() => done('')); return; } } catch (e) {}
      done('');
    };
    try {
      const xhr = new XMLHttpRequest();
      xhr.open('GET', url, true);
      xhr.onload = function () { done(xhr.responseText); };
      xhr.onerror = fallback;
      xhr.send();
    } catch (e) { fallback(); }
  });
}

async function init() {
  loadState();
  await loadDB();
  syncToAndroid(); renderFishy(); renderLists(); updateStatsUI();
}
window.addEventListener('load', init);
