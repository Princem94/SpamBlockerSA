js_v2 = """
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
  alert('Caller ID Preview (' + mode + '):\\n🛡️ Incoming Call: +27 87 350 0000\\nTag: SA VoIP / Suspected Spam');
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
"""
with open("www/js/app.js", "a") as f:
    f.write("\n" + js_v2.strip() + "\n")
print("Updated app.js with Caller ID Style, Preview & Native Stats Sync!")
