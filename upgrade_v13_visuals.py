with open("www/index.html", "r") as f: html = f.read()

# 1. Replace text pill bar with Truecaller-style visual phone cards (Noctis & Marigold)
old_cid = """    <div class="card">
      <div style="font-weight:700; margin-bottom:8px;">Caller ID Display Style</div>
      <div class="pill-toggle" style="margin:0;">
        <button id="cid-popup" class="active" onclick="setCidStyle('popup')">Classic Popup</button>
        <button id="cid-full" onclick="setCidStyle('full')">Full Screen</button>
      </div>"""

new_cid = """    <div class="card">
      <div style="font-weight:700; margin-bottom:10px;">Caller ID Display Style</div>
      <div style="display:grid; grid-template-columns:1fr 1fr; gap:10px; margin-bottom:10px;">
        <div id="cid-full" onclick="setCidStyle('full')" style="background:#171928; border:2px solid #3B4060; border-radius:14px; padding:12px 8px; text-align:center; cursor:pointer; transition:0.2s;">
          <svg viewBox="0 0 80 130" width="64" height="104" style="margin:0 auto 8px; display:block;">
            <rect x="6" y="2" width="68" height="126" rx="12" fill="#1F2235" stroke="#4B527A" stroke-width="3"/>
            <rect x="9" y="6" width="62" height="118" rx="9" fill="url(#fsGrad)"/>
            <defs><linearGradient id="fsGrad" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#E3A419"/><stop offset="65%" stop-color="#282C44"/><stop offset="100%" stop-color="#171928"/></linearGradient></defs>
            <circle cx="40" cy="34" r="11" fill="#1F2235" opacity="0.85"/>
            <rect x="22" y="51" width="36" height="5" rx="2.5" fill="#F4F5F8"/>
            <rect x="27" y="60" width="26" height="4" rx="2" fill="#F4F5F8" opacity="0.7"/>
            <circle cx="26" cy="105" r="7" fill="#22C55E"/><circle cx="54" cy="105" r="7" fill="#E05263"/>
          </svg>
          <div style="font-size:0.82rem; font-weight:700;">Full Screen</div>
          <div style="font-size:0.68rem; color:var(--muted);">Recommended</div>
        </div>
        <div id="cid-popup" onclick="setCidStyle('popup')" style="background:#171928; border:2px solid var(--marigold); border-radius:14px; padding:12px 8px; text-align:center; cursor:pointer; transition:0.2s;">
          <svg viewBox="0 0 80 130" width="64" height="104" style="margin:0 auto 8px; display:block;">
            <rect x="6" y="2" width="68" height="126" rx="12" fill="#1F2235" stroke="#4B527A" stroke-width="3"/>
            <rect x="9" y="6" width="62" height="118" rx="9" fill="#141624"/>
            <rect x="13" y="46" width="54" height="32" rx="6" fill="#E3A419"/>
            <circle cx="24" cy="62" r="6" fill="#1F2235"/>
            <rect x="34" y="56" width="26" height="4.5" rx="2" fill="#1F2235"/>
            <rect x="34" y="64" width="18" height="3.5" rx="1.5" fill="#1F2235" opacity="0.75"/>
          </svg>
          <div style="font-size:0.82rem; font-weight:700;">Classic Popup</div>
          <div style="font-size:0.68rem; color:var(--muted);">Floating card</div>
        </div>
      </div>"""

html = html.replace(old_cid, new_cid)

# 2. Add search input inside Safe List header card
old_safe = """      <div class="sub" style="margin-bottom:0;">Always allowed to ring through</div>
    </div>"""
new_safe = """      <div class="sub" style="margin-bottom:10px;">Always allowed to ring through (65 lines)</div>
      <input type="text" id="safe-search" placeholder="Search department or number (e.g. SARS, 012)..." oninput="renderLists()" style="margin-bottom:0;" />
    </div>"""
html = html.replace(old_safe, new_safe)

with open("www/index.html", "w") as f: f.write(html)

# 3. Update setCidStyle border highlight & Safe List search filter in app.js
with open("www/js/app.js", "r") as f: js = f.read()

js_patch = """
setCidStyle = function(style) {
  state.rules.cidStyle = style;
  const p = document.getElementById('cid-popup'), fl = document.getElementById('cid-full');
  if (p && fl) {
    p.style.borderColor = style === 'popup' ? '#E3A419' : '#3B4060';
    p.style.background = style === 'popup' ? 'rgba(227,164,25,0.08)' : '#171928';
    fl.style.borderColor = style === 'full' ? '#E3A419' : '#3B4060';
    fl.style.background = style === 'full' ? 'rgba(227,164,25,0.08)' : '#171928';
  }
  saveState();
};

const origRenderLists = renderLists;
renderLists = function() {
  origRenderLists();
  const q = (document.getElementById('safe-search')?.value || '').toLowerCase();
  const safeDiv = document.getElementById('safelist-items');
  safeDiv.innerHTML = Object.entries(saDB.safe_whitelist || {})
    .filter(([num, info]) => !q || num.includes(q) || info.name.toLowerCase().includes(q) || info.dept.toLowerCase().includes(q))
    .map(([num, info]) => `
    <div class="card row">
      <div>
        <div style="font-weight:700; color:var(--marigold);">${info.name}</div>
        <div style="font-size:0.8rem; color:var(--muted);">${num} • ${info.dept}</div>
      </div>
      <span style="font-size:0.75rem; background:#1F2235; padding:4px 10px; border-radius:12px;">Protected</span>
    </div>`).join('');
};
"""
with open("www/js/app.js", "a") as f: f.write("\n" + js_patch.strip() + "\n")
print("Added visual Full Screen / Classic Popup phone cards & Safe List search!")
