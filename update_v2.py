with open("www/index.html", "r") as f: html = f.read()

old_test = """    <div class="card">
      <div style="font-weight:700; margin-bottom:8px;">Test Caller ID & Blocker</div>
      <input type="text" id="test-num" placeholder="e.g. 011 285 8004 or 0800 00 7277" />
      <button class="btn-sm" style="width:100%; padding:10px;" onclick="runTest()">Simulate Incoming Call</button>
      <div id="test-result" style="margin-top:10px; font-size:0.85rem; color:var(--marigold);"></div>
    </div>"""

new_hero = """    <div class="card" style="background:linear-gradient(145deg,#3A1D28,#282C44); border:1px solid rgba(224,82,99,0.35);">
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <span style="font-size:0.75rem; color:#FF8A98; font-weight:700; letter-spacing:0.5px;">🚫 LAST BLOCKED SPAM</span>
        <span id="last-time" style="font-size:0.72rem; color:var(--muted);">Ready</span>
      </div>
      <div id="last-caller" style="font-size:1.15rem; font-weight:800; margin:6px 0 2px;">RCS Group Telemarketing</div>
      <div id="last-num" style="font-size:0.85rem; color:var(--muted); margin-bottom:10px;">+27 11 285 8000 • Auto-rejected</div>
      <div style="display:flex; gap:8px;">
        <button class="btn-sm" style="background:rgba(255,255,255,0.1); color:#fff; flex:1;" onclick="nav('blacklist', document.querySelectorAll('.nav button')[1])">View Blacklist</button>
        <button class="btn-sm" style="background:#E05263; color:#fff;" onclick="previewOverlay()">Preview Alert</button>
      </div>
    </div>
    <div class="card">
      <div style="font-weight:700; margin-bottom:8px;">Caller ID Display Style</div>
      <div class="pill-toggle" style="margin:0;">
        <button id="cid-popup" class="active" onclick="setCidStyle('popup')">Classic Popup</button>
        <button id="cid-full" onclick="setCidStyle('full')">Full Screen</button>
      </div>
      <label class="row" style="font-size:0.85rem; margin-top:8px; padding-bottom:0;">
        <span>After-call quick block summary</span>
        <input type="checkbox" id="sw-aftercall" checked onchange="toggleRule('afterCall', this.checked)" />
      </label>
    </div>"""

html = html.replace(old_test, new_hero)
with open("www/index.html", "w") as f: f.write(html)
print("Replaced simulator with Last Blocked Hero & Caller ID Style!")
