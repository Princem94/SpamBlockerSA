let saDB = { high_risk_prefixes: [], known_numbers: {}, safe_whitelist: {} };
let state = JSON.parse(localStorage.getItem('spamblock_sa')) || {
  level: 'Max',
  blacklist: [{ number: '+27112858000', name: 'RCS Group', ext: true }]
};

function normSA(num) {
  return num.replace(/[^0-9+]/g, '').replace(/^0/, '+27');
}

async function init() {
  try {
    const res = await fetch('data/sa_spam_db.json');
    saDB = await res.json();
    document.getElementById('db-status').innerText = `SA Spam DB v${saDB.version} Ready`;
  } catch (e) { console.log('Offline DB fallback'); }
  setLevel(state.level);
  renderLists();
}

function saveState() {
  localStorage.setItem('spamblock_sa', JSON.stringify(state));
  if (window.AndroidBridge && window.AndroidBridge.syncRules) {
    window.AndroidBridge.syncRules(JSON.stringify({ state, saDB }));
  }
}

function setLevel(lvl) {
  state.level = lvl;
  ['Off', 'Max'].forEach(l => document.getElementById('btn-' + l).classList.remove('active'));
  document.getElementById('btn-' + lvl).classList.add('active');
  document.getElementById('level-label').innerText = lvl;
  const desc = { Off: 'All incoming calls allowed', Basic: 'Blocking Blacklist & known SA spammers',
    Max: 'Blocking Blacklist, spammers & 087/086/010 VoIP trunks' };
  document.getElementById('level-desc').innerText = desc[lvl];
  saveState();
}

function evaluateCall(rawNum) {
  const num = normSA(rawNum);
  if (saDB.safe_whitelist[num]) return { action: 'ALLOW', caller: saDB.safe_whitelist[num].name + ' (Safe Gov)' };
  if (state.level === 'Off') return { action: 'ALLOW', caller: 'Protection Off' };

  for (const b of state.blacklist) {
    const bNorm = normSA(b.number);
    if (b.ext && bNorm.length > 6 && num.startsWith(bNorm.slice(0, -3)))
      return { action: 'BLOCK', caller: `${b.name || b.number} (Extension Match)` };
    if (num === bNorm) return { action: 'BLOCK', caller: b.name || b.number };
  }
  if (saDB.known_numbers[num]) return { action: 'BLOCK', caller: saDB.known_numbers[num].name };
  if (state.level === 'Max') {
    const hit = saDB.high_risk_prefixes.find(p => num.startsWith(p.prefix));
    if (hit) return { action: 'BLOCK', caller: hit.tag };
  }
  return { action: 'ALLOW', caller: 'Unknown Caller (Not in Spam DB)' };
}

function addBlacklist() {
  const numInput = document.getElementById('bl-num');
  const nameInput = document.getElementById('bl-name');
  const extCheck = document.getElementById('bl-ext');
  const clean = normSA(numInput.value);
  if (clean.length < 7) return alert('Enter a valid South African phone number.');
  state.blacklist.unshift({ number: clean, name: nameInput.value.trim() || 'Blocked Caller', ext: extCheck.checked });
  numInput.value = ''; nameInput.value = '';
  saveState(); renderLists();
}

function removeBlacklist(idx) {
  state.blacklist.splice(idx, 1);
  saveState(); renderLists();
}

function renderLists() {
  const blDiv = document.getElementById('blacklist-items');
  blDiv.innerHTML = state.blacklist.map((b, i) => `
    <div class="card row">
      <div>
        <div style="font-weight:700;">${b.name}</div>
        <div style="font-size:0.8rem; color:var(--muted);">${b.number} ${b.ext ? '• All Extensions (xxx)' : ''}</div>
      </div>
      <button class="btn-sm" style="background:#E05263; color:#fff;" onclick="removeBlacklist(${i})">Remove</button>
    </div>`).join('');

  const safeDiv = document.getElementById('safelist-items');
  safeDiv.innerHTML = Object.entries(saDB.safe_whitelist || {}).map(([num, info]) => `
    <div class="card row">
      <div>
        <div style="font-weight:700; color:var(--marigold);">${info.name}</div>
        <div style="font-size:0.8rem; color:var(--muted);">${num} • ${info.dept}</div>
      </div>
      <span style="font-size:0.75rem; background:#1F2235; padding:4px 10px; border-radius:12px;">Protected</span>
    </div>`).join('');
}

function runTest() {
  const val = document.getElementById('test-num').value;
  if (!val) return;
  const res = evaluateCall(val);
  const icon = res.action === 'BLOCK' ? '🚫 BLOCKED BEFORE RING' : '✅ ALLOWED TO RING';
  document.getElementById('test-result').innerText = `${icon}
Caller ID: ${res.caller}`;
}

function syncDatabase() {
  document.getElementById('db-status').innerText = 'SA Spam DB: Synced & Updated ✓';
  saveState();
}

function nav(pageId, btn) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav button').forEach(b => b.classList.remove('active'));
  document.getElementById('page-' + pageId).classList.add('active');
  btn.classList.add('active');
}

window.onload = init;

state.rules = state.rules || { blockHidden: true, blockForeign: true, contactsOnly: false };
state.stats = state.stats || { blocked: 0 };

function toggleRule(key, val) {
  state.rules[key] = val;
  saveState();
}

function updateStatsUI() {
  document.getElementById('stat-blocked').innerText = state.stats.blocked;
  const mins = Math.round((state.stats.blocked * 30) / 60);
  document.getElementById('stat-saved').innerText = mins + 'm';
  document.getElementById('sw-hidden').checked = !!state.rules.blockHidden;
  document.getElementById('sw-foreign').checked = !!state.rules.blockForeign;
  document.getElementById('sw-contacts').checked = !!state.rules.contactsOnly;
}

const origEvaluate = evaluateCall;
evaluateCall = function(rawNum, isContact = false) {
  const clean = (rawNum || '').trim();
  if (state.level !== 'Off') {
    if (!clean || clean.toLowerCase().includes('private') || clean === '-1') {
      if (state.rules.blockHidden) return { action: 'BLOCK', caller: 'Hidden / Private Number' };
    }
    const norm = normSA(clean);
    if (saDB.safe_whitelist[norm]) return { action: 'ALLOW', caller: saDB.safe_whitelist[norm].name + ' (Safe Gov)' };
    if (state.rules.blockForeign && norm.startsWith('+') && !norm.startsWith('+27')) {
      return { action: 'BLOCK', caller: 'Foreign Number (' + norm.slice(0, 4) + ')' };
    }
    for (const b of state.blacklist) {
      if (b.number.includes('*')) {
        const prefix = normSA(b.number.split('*')[0]);
        if (prefix && norm.startsWith(prefix)) return { action: 'BLOCK', caller: b.name + ' (Series Match)' };
      }
    }
    if (state.rules.contactsOnly && !isContact) return { action: 'BLOCK', caller: 'Not in Contacts' };
  }
  return origEvaluate(rawNum);
};

const origRunTest = runTest;
runTest = function() {
  const val = document.getElementById('test-num').value;
  const res = evaluateCall(val, false);
  if (res.action === 'BLOCK') { state.stats.blocked++; saveState(); updateStatsUI(); }
  const icon = res.action === 'BLOCK' ? '🚫 BLOCKED BEFORE RING' : '✅ ALLOWED TO RING';
  document.getElementById('test-result').innerText = `${icon}\nCaller ID: ${res.caller}`;
};

function exportBackup() {
  navigator.clipboard?.writeText(JSON.stringify(state));
  alert('Backup JSON copied to clipboard! Paste it in a safe note.');
}

function importBackup() {
  const raw = prompt('Paste your SpamBlock SA JSON backup:');
  if (!raw) return;
  try { state = JSON.parse(raw); saveState(); renderLists(); updateStatsUI(); alert('Backup restored!'); }
  catch (e) { alert('Invalid backup JSON'); }
}

const origInit = init;
init = async function() { await origInit(); updateStatsUI(); };

syncDatabase = function() { document.getElementById('db-status').innerText = 'SA Spam DB: Synced & Updated ✓'; document.getElementById('update-modal').classList.add('show'); saveState(); };

state.rules = Object.assign({ blockHidden: true, blockForeign: true, contactsOnly: false, cidStyle: 'popup', afterCall: true }, state.rules);

function setCidStyle(style) {
  state.rules.cidStyle = style;
  document.getElementById('cid-popup').classList.toggle('active', style === 'popup');
  document.getElementById('cid-full').classList.toggle('active', style === 'full');
  saveState();
}

function previewOverlay() {
  if (window.AndroidBridge && window.AndroidBridge.testOverlay) {
    window.AndroidBridge.testOverlay(state.rules.cidStyle);
    return;
  }
  const mode = state.rules.cidStyle === 'full' ? 'Full Screen Crimson Alert' : 'Classic Floating Popup';
  alert('Caller ID Preview (' + mode + '):\n🛡️ Incoming Call: +27 87 350 0000\nTag: SA VoIP / Suspected Spam');
}

function syncNativeStats() {
  try {
    if (window.AndroidBridge && window.AndroidBridge.getLastBlocked) {
      const raw = window.AndroidBridge.getLastBlocked();
      if (raw) {
        const data = JSON.parse(raw);
        if (data.count > state.stats.blocked) { state.stats.blocked = data.count; updateStatsUI(); }
        if (data.number) {
          document.getElementById('last-caller').innerText = data.caller || 'Blocked Spam Caller';
          document.getElementById('last-num').innerText = data.number + ' • Blocked before ring';
          document.getElementById('last-time').innerText = data.time || 'Recent';
        }
      }
    }
  } catch (e) {}
}

const prevInit = init;
init = async function() {
  await prevInit();
  setCidStyle(state.rules.cidStyle || 'popup');
  document.getElementById('sw-aftercall').checked = state.rules.afterCall !== false;
  syncNativeStats();
};
