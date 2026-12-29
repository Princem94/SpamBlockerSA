with open("www/index.html", "r") as f: html = f.read()

old_form = """      <div class="row" style="margin-bottom:8px;">
        <span style="font-weight:700;" id="add-safe-title">+ Add to Safe List</span>
        <button class="btn-sm" style="background:rgba(227,164,25,0.18); color:var(--marigold);" onclick="pickPhoneContact()">📇 Pick Contact</button>
      </div>
      <input type="text" id="safe-num" placeholder="e.g. 011 855 1674" />
      <input type="text" id="safe-name" placeholder="Name (e.g. Daxina Primary / Mom)" />"""

new_form = """      <div class="row" style="margin-bottom:10px; gap:6px; align-items:flex-start;">
        <div style="flex:1;">
          <div style="font-weight:700; font-size:0.95rem;" id="add-safe-title">+ Add Contact</div>
          <div style="font-size:0.74rem; color:var(--muted);">(Add your contacts to safe list)</div>
        </div>
        <button class="btn-sm" style="background:rgba(227,164,25,0.18); color:var(--marigold);" onclick="pickPhoneContact()">📇 Pick 1</button>
        <button class="btn-sm" style="background:rgba(227,164,25,0.28); color:var(--marigold);" onclick="openMultiPicker()">👥 Multiple</button>
      </div>
      <input type="text" id="safe-name" placeholder="Name (e.g. Mom / Daxina Primary)" />
      <input type="text" id="safe-num" placeholder="Number (e.g. 011 855 1674)" />
      <div id="multi-picker-box" style="display:none; background:#171928; border:1px solid #E3A419; border-radius:10px; padding:10px; margin-bottom:10px;">
        <div class="row" style="margin-bottom:6px;"><span style="font-weight:700; font-size:0.82rem; color:var(--marigold);">Select Contacts for Group</span><button class="btn-sm" onclick="document.getElementById('multi-picker-box').style.display='none'">✕</button></div>
        <input type="text" id="multi-filter" placeholder="Search name..." oninput="filterMultiContacts()" style="margin-bottom:6px; padding:8px;" />
        <div id="multi-contact-list" style="max-height:190px; overflow-y:auto; font-size:0.84rem;"></div>
        <button class="btn btn-gold" style="margin-top:8px; padding:9px;" onclick="saveMultiContacts()">Add Selected to Group</button>
      </div>"""

html = html.replace(old_form, new_form)
with open("www/index.html", "w") as f: f.write(html)

with open("www/js/app.js", "r") as f: js = f.read()
js = js.replace("document.getElementById('add-safe-title').innerText = activeSafeGroup === 'All' ? '+ Add to Safe List' : '+ Add to ' + activeSafeGroup;", "")

v14_js = """
let allPhoneContacts = [];
function openMultiPicker() {
  const box = document.getElementById('multi-picker-box');
  box.style.display = 'block';
  if (window.AndroidBridge && window.AndroidBridge.getAllContacts) {
    try { allPhoneContacts = JSON.parse(window.AndroidBridge.getAllContacts()); } catch(e) { allPhoneContacts = []; }
  }
  filterMultiContacts();
}
function filterMultiContacts() {
  const q = (document.getElementById('multi-filter')?.value || '').toLowerCase();
  const list = document.getElementById('multi-contact-list');
  const shown = allPhoneContacts.filter(c => c.name.toLowerCase().includes(q) || c.num.includes(q)).slice(0, 80);
  list.innerHTML = !shown.length ? '<div style="color:var(--muted);padding:8px;">Grant Contacts permission when prompted, then tap Multiple again.</div>' :
    shown.map(c => `<label style="display:flex;align-items:center;gap:8px;padding:6px 4px;border-bottom:1px solid rgba(255,255,255,0.06);"><input type="checkbox" class="mc-chk" data-name="${c.name.replace(/"/g,'')}" data-num="${c.num}" style="width:auto;margin:0;" /><div><div style="font-weight:700;">${c.name}</div><div style="font-size:0.75rem;color:var(--muted);">${c.num}</div></div></label>`).join('');
}
function saveMultiContacts() {
  const dept = document.getElementById('safe-cat').value;
  state.customSafe = state.customSafe || {};
  document.querySelectorAll('.mc-chk:checked').forEach(el => {
    const num = normalizeSA(el.dataset.num);
    if (num) { state.customSafe[num] = { name: el.dataset.name, dept }; delete state.customSpam[num]; }
  });
  document.getElementById('multi-picker-box').style.display = 'none';
  saveState(); syncToAndroid(); renderLists();
}

const _prevRenderListsV14 = renderLists;
renderLists = function() {
  _prevRenderListsV14();
  const allSpam = Object.assign({}, saDB.exact_spam || {}, state.customSpam || {});
  const blBox = document.getElementById('blacklist-items');
  if (blBox) blBox.innerHTML = Object.entries(allSpam).map(([num, v]) =>
    `<div class="card row"><div><div style="font-weight:700;">${v.name || 'Blocked Caller'}</div><div style="font-size:0.8rem;color:var(--muted);">${num} • ${v.cat || 'Spam'}</div></div>${state.customSpam && state.customSpam[num] ? `<button class="btn btn-danger" style="width:auto;padding:6px 12px;" onclick="removeCustomSpam('${num}')">Remove</button>` : `<span style="font-size:0.74rem;background:#1F2235;color:#E3A419;padding:4px 10px;border-radius:12px;">Blocked DB</span>`}</div>`).join('');
};
"""
with open("www/js/app.js", "w") as f: f.write(js + "\n" + v14_js.strip() + "\n")
print("Web v1.4 OK: + Add Contact header, Name-first inputs, Multi-Contact Picker & 129 Blacklist ready!")
