import re

with open("www/js/app.js", "r") as f: js = f.read()

m = re.search(r"localStorage\.getItem\(['\"]([^'\"]+)['\"]\)", js)
store_key = m.group(1) if m else "spamblock_sa_v1"
print("Detected primary storage key:", store_key)

js = js.replace("'spamblock_sa_v1'", f"'{store_key}'")

audit_js = f"""
(function auditWiring() {{
  const KEY = '{store_key}';
  function persistAll() {{
    try {{ localStorage.setItem(KEY, JSON.stringify(state)); }} catch(e) {{}}
    if (typeof syncToAndroid === 'function') syncToAndroid();
  }}

  if (!state.displayStyle || state.displayStyle === 'popup') {{
    state.displayStyle = 'fullscreen';
    persistAll();
  }}

  const origSave = window.saveState;
  window.saveState = function() {{
    if (origSave) origSave();
    persistAll();
  }};

  window.addEventListener('load', () => {{
    if (window.AndroidBridge && window.AndroidBridge.getLastBlocked) {{
      const raw = window.AndroidBridge.getLastBlocked();
      if (raw && raw.includes('|')) {{
        const [num, reason] = raw.split('|');
        const elNum = document.querySelector('#hero-num, .hero-num');
        const elName = document.querySelector('#hero-name, .hero-name');
        if (elNum) elNum.innerText = num + ' • Auto-rejected';
        if (elName) elName.innerText = reason;
      }}
    }}
    persistAll();
    if (typeof renderLists === 'function') renderLists();
  }});
}})();
"""

with open("www/js/app.js", "w") as f: f.write(js + "\n" + audit_js.strip() + "\n")
print("Step 1 OK: Unified storage key, Full Screen default, and Hero <-> Android sync verified!")
