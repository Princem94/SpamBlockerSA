import os, zlib, struct

os.makedirs("www/icons/groups", exist_ok=True)
def make_png(path, pattern):
    W, H, raw = 64, 64, bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            dx, dy = x - 32, y - 32
            hit = (pattern == 0 and abs(dx) < 16 and abs(dy) < 14 and (y % 6 != 0)) or \
                  (pattern == 1 and abs(dx) < 13 and abs(dy) < 17 and (x % 6 != 0)) or \
                  (pattern == 2 and abs(dx) < 17 and -8 < dy < 14) or \
                  (pattern == 3 and (dx*dx + (dy+5)**2 < 64 or (abs(dx) < 14 and 4 < dy < 16))) or \
                  (pattern == 4 and ((dx+7)**2 + dy*dy < 64 or (dx-7)**2 + dy*dy < 64)) or \
                  (pattern == 5 and (dx*dx + dy*dy < 196) and (dx*dx + dy*dy > 64))
            raw.extend((0xE3, 0xA4, 0x19) if hit else (0x17, 0x19, 0x28))
    ck = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n" + ck(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)) + ck(b"IDAT", zlib.compress(bytes(raw))) + ck(b"IEND", b"")
    with open(path, "wb") as f: f.write(png)

for i, name in enumerate(["gov", "companies", "work", "family", "relatives", "misc"]):
    make_png(f"www/icons/groups/{name}.png", i)

with open("www/index.html", "r") as f: html = f.read()

fishy = """    <div class="card" id="fishy-card" style="border-color:rgba(227,164,25,0.45);">
      <div class="row" style="margin-bottom:6px;"><span style="font-weight:700; color:var(--marigold);">⚠️ Fishy Number Suggestions</span><span style="font-size:0.75rem; color:var(--muted);">Review</span></div>
      <div id="fishy-list" style="font-size:0.84rem; color:var(--muted);">No suspicious unknown callers flagged yet.</div>
    </div>\n"""
if 'id="fishy-card"' not in html:
    html = html.replace('    <div class="card">\n      <div style="font-weight:700; margin-bottom:10px;">Caller ID Display Style</div>', fishy + '    <div class="card">\n      <div style="font-weight:700; margin-bottom:10px;">Caller ID Display Style</div>')

groups_ui = """    <div id="safe-groups" style="display:grid; grid-template-columns:repeat(3,1fr); gap:8px; margin-bottom:12px;"></div>
    <div class="card">
      <div class="row" style="margin-bottom:8px;">
        <span style="font-weight:700;" id="add-safe-title">+ Add to Safe List</span>
        <button class="btn-sm" style="background:rgba(227,164,25,0.18); color:var(--marigold);" onclick="pickPhoneContact()">📇 Pick Contact</button>
      </div>
      <input type="text" id="safe-num" placeholder="e.g. 011 855 1674" />
      <input type="text" id="safe-name" placeholder="Name (e.g. Daxina Primary / Mom)" />
      <select id="safe-cat">
        <option value="Government">Government</option>
        <option value="Trusted Companies">Trusted Companies</option>
        <option value="Work">Work</option>
        <option value="Family and Friends">Family and Friends</option>
        <option value="Relatives">Relatives</option>
        <option value="Miscellaneous">Miscellaneous</option>
      </select>
      <button class="btn btn-gold" onclick="addCustomSafe()">Allow Always (Add to Group)</button>
    </div>\n"""
if 'id="safe-groups"' not in html:
    html = html.replace('<div id="safelist-items"></div>', groups_ui + '    <div id="safelist-items"></div>')

with open("www/index.html", "w") as f: f.write(html)
print("Step 2 OK: Created 6 group PNG icons, group grid, & Contact Picker button!")
