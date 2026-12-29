with open("www/js/app.js", "r") as f: js = f.read()

patch = """
window.addCustomSafe = function() {
  const raw = document.getElementById('safe-num').value;
  const num = normalizeSA(raw) || raw.replace(/[^0-9+]/g, '');
  const name = document.getElementById('safe-name').value.trim() || 'Trusted Contact';
  const dept = document.getElementById('safe-cat').value || 'Family and Friends';
  if (!num) return;
  state.customSafe = state.customSafe || {};
  state.customSpam = state.customSpam || {};
  state.customSafe[num] = { name: name, dept: dept };
  delete state.customSpam[num];
  document.getElementById('safe-num').value = '';
  document.getElementById('safe-name').value = '';
  try { localStorage.setItem('spamblock_sa_v1', JSON.stringify(state)); } catch(e) {}
  syncToAndroid();
  renderLists();
};

window.saveMultiContacts = function() {
  const dept = document.getElementById('safe-cat').value || 'Family and Friends';
  state.customSafe = state.customSafe || {};
  state.customSpam = state.customSpam || {};
  document.querySelectorAll('.mc-chk:checked').forEach(el => {
    const num = normalizeSA(el.dataset.num) || String(el.dataset.num || '').replace(/[^0-9+]/g, '');
    if (num) { state.customSafe[num] = { name: el.dataset.name || 'Trusted Contact', dept: dept }; delete state.customSpam[num]; }
  });
  document.getElementById('multi-picker-box').style.display = 'none';
  try { localStorage.setItem('spamblock_sa_v1', JSON.stringify(state)); } catch(e) {}
  syncToAndroid();
  renderLists();
};

syncToAndroid();
"""
with open("www/js/app.js", "w") as f: f.write(js + "\n" + patch.strip() + "\n")
print("Fix Step 1 OK: Safe List saving & instant Android CallScreeningService sync wired!")
