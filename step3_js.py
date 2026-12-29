import json, re

with open("www/data/sa_spam_db.json", "r") as f: db = json.load(f)
for k, v in db.get("safe_whitelist", {}).items():
    v["dept"] = "Work" if "Daxina" in v.get("name", "") else "Government"

with open("www/js/app.js", "r") as f: js = f.read()
js = re.sub(r"let saDB = \{.*?\};", lambda m: "let saDB = " + json.dumps(db) + ";", js, count=1, flags=re.S)

v13_js = """
let activeSafeGroup = 'All';
const SAFE_GROUPS = [
  { id: 'Government', icon: 'icons/groups/gov.png' },
  { id: 'Trusted Companies', icon: 'icons/groups/companies.png' },
  { id: 'Work', icon: 'icons/groups/work.png' },
  { id: 'Family and Friends', icon: 'icons/groups/family.png' },
  { id: 'Relatives', icon: 'icons/groups/relatives.png' },
  { id: 'Miscellaneous', icon: 'icons/groups/misc.png' }
];

function selectSafeGroup(grp) {
  activeSafeGroup = (activeSafeGroup === grp) ? 'All' : grp;
  if (activeSafeGroup !== 'All') document.getElementById('safe-cat').value = activeSafeGroup;
  document.getElementById('add-safe-title').innerText = activeSafeGroup === 'All' ? '+ Add to Safe List' : '+ Add to ' + activeSafeGroup;
  renderLists();
}

function pickPhoneContact() {
  if (window.AndroidBridge && window.AndroidBridge.pickContact) { window.AndroidBridge.pickContact(); return; }
  alert('Contact Picker opens your Android Phonebook once compiled into the APK.');
}

function onContactPicked(name, rawNum) {
  const num = normalizeSA(rawNum);
  if (num) document.getElementById('safe-num').value = num;
  if (name) document.getElementById('safe-name').value = name;
}

function syncToAndroid() {
  if (window.AndroidBridge && window.AndroidBridge.syncLists) {
    const safeNums = Object.keys(saDB.safe_whitelist || {}).concat(Object.keys(state.customSafe || {}));
    const spamNums = Object.keys(saDB.exact_spam || {}).concat(Object.keys(state.customSpam || {}));
    window.AndroidBridge.syncLists(JSON.stringify(safeNums), JSON.stringify(spamNums), JSON.stringify(state.rules));
  }
}

function addCustomSafe() {
  const num = normalizeSA(document.getElementById('safe-num').value);
  const name = document.getElementById('safe-name').value.trim() || 'Trusted Contact';
  const dept = document.getElementById('safe-cat').value;
  if (!num) return;
  state.customSafe = Object.assign(state.customSafe || {}, { [num]: { name, dept } });
  delete state.customSpam[num];
  document.getElementById('safe-num').value = ''; document.getElementById('safe-name').value = '';
  saveState(); syncToAndroid(); renderLists();
}

function removeCustomSafe(num) {
  if (state.customSafe) delete state.customSafe[num];
  saveState(); syncToAndroid(); renderLists();
}

function flagFishyCaller(raw) {
  const clean = normalizeSA(raw);
  const allSpam = Object.assign({}, saDB.exact_spam || {}, state.customSpam || {});
  const trunk = clean.slice(0, 9);
  const neighbor = Object.entries(allSpam).find(([k]) => k.startsWith(trunk) && k !== clean);
  const prefReason = Object.entries(saDB.fishy_prefixes || {}).find(([p]) => clean.startsWith(p));
  const reason = neighbor ? ('Same trunk as blocked: ' + neighbor[1].name) : (prefReason ? prefReason[1] : null);
  if (!reason) return;
  state.fishyQueue = state.fishyQueue || [];
  if (!state.fishyQueue.some(x => x.num === clean)) {
    state.fishyQueue.unshift({ num: clean, reason }); state.fishyQueue = state.fishyQueue.slice(0, 6);
    saveState(); renderFishy();
  }
}

function resolveFishy(num, act) {
  state.fishyQueue = (state.fishyQueue || []).filter(x => x.num !== num);
  if (act === 'block') state.customSpam[num] = { name: 'Blocked Fishy Caller', cat: 'Suspected Spam' };
  else state.customSafe = Object.assign(state.customSafe || {}, { [num]: { name: 'Verified Caller', dept: 'Trusted Companies' } });
  saveState(); syncToAndroid(); renderFishy(); renderLists();
}

function renderFishy() {
  const box = document.getElementById('fishy-list'), q = state.fishyQueue || [];
  if (!box) return;
  box.innerHTML = !q.length ? 'No suspicious unknown callers flagged yet. Cousin extensions & 087/0860 callers appear here.' : q.map(x =>
    `<div style="background:#171928;padding:10px;border-radius:10px;margin-top:8px;"><div style="font-weight:700;">${x.num}</div><div style="font-size:0.76rem;color:var(--marigold);margin-bottom:8px;">${x.reason}</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;"><button class="btn btn-danger" style="padding:7px;font-size:0.78rem;" onclick="resolveFishy('${x.num}','block')">Block</button><button class="btn btn-ghost" style="padding:7px;font-size:0.78rem;" onclick="resolveFishy('${x.num}','safe')">Mark Safe</button></div></div>`).join('');
}

const _prevRenderLists = renderLists;
renderLists = function() {
  _prevRenderLists();
  const q = (document.getElementById('safe-search')?.value || '').toLowerCase();
  const merged = Object.assign({}, saDB.safe_whitelist || {}, state.customSafe || {});
  const gBox = document.getElementById('safe-groups');
  if (gBox) gBox.innerHTML = SAFE_GROUPS.map(g => {
    const cnt = Object.values(merged).filter(v => v.dept === g.id).length;
    const on = activeSafeGroup === g.id;
    return `<div onclick="selectSafeGroup('${g.id}')" style="background:${on ? 'rgba(227,164,25,0.14)' : '#282C44'};border:1.5px solid ${on ? '#E3A419' : 'rgba(255,255,255,0.06)'};border-radius:12px;padding:10px 6px;text-align:center;cursor:pointer;"><img src="${g.icon}" width="32" height="32" style="border-radius:8px;margin-bottom:4px;"/><div style="font-size:0.74rem;font-weight:700;line-height:1.15;">${g.id}</div><div style="font-size:0.68rem;color:var(--marigold);margin-top:2px;">${cnt}</div></div>`;
  }).join('');
  document.getElementById('safelist-items').innerHTML = Object.entries(merged)
    .filter(([num, v]) => (activeSafeGroup === 'All' || v.dept === activeSafeGroup) && (!q || num.includes(q) || v.name.toLowerCase().includes(q) || v.dept.toLowerCase().includes(q)))
    .map(([num, v]) => `<div class="card row"><div><div style="font-weight:700;color:var(--marigold);">${v.name}</div><div style="font-size:0.8rem;color:var(--muted);">${num} • ${v.dept}</div></div>${state.customSafe && state.customSafe[num] ? `<button class="btn btn-ghost" style="width:auto;padding:6px 12px;" onclick="removeCustomSafe('${num}')">Remove</button>` : `<span style="font-size:0.75rem;background:#1F2235;padding:4px 10px;border-radius:12px;">Protected</span>`}</div>`).join('');
  renderFishy();
};
window.addEventListener('load', () => { syncToAndroid(); renderFishy(); });
"""
with open("www/js/app.js", "w") as f: f.write(js + "\n" + v13_js.strip() + "\n")
print("Step 3 OK: Wired 6 Safe List groups, Contact Picker callback & Trunk Detection!")
