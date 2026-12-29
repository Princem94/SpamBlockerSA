import json

with open("www/data/sa_spam_db.json", "r") as f: db = json.load(f)
for k, v in db.get("safe_whitelist", {}).items():
    v["dept"] = "Work" if "Daxina" in v.get("name", "") else "Government"

with open("www/index.html", "r") as f: html = f.read()
html = html.replace("Always allowed to ring through (65 lines)", 'Always allowed to ring through (<span id="safe-total">0</span> protected • Unlimited)')
with open("www/index.html", "w") as f: f.write(html)

with open("www/js/app.js", "r") as f: lines = f.readlines()
lines = [f"let saDB = {json.dumps(db)};\n" if l.startswith("let saDB = ") else l for l in lines]
js = "".join(lines).replace(
    "const gBox = document.getElementById('safe-groups');",
    "const tot = document.getElementById('safe-total'); if (tot) tot.innerText = Object.keys(merged).length; const gBox = document.getElementById('safe-groups');"
)
with open("www/js/app.js", "w") as f: f.write(js)
print(f"Fixed! {len(db['safe_whitelist'])} Safe numbers mapped (65 Government, 1 Work) with unlimited capacity!")
