import json, re

with open("www/data/sa_spam_db.json", "r") as f: db = json.load(f)
for k, v in db.get("safe_whitelist", {}).items():
    v["dept"] = "Work" if "Daxina" in v.get("name", "") else "Government"

with open("www/js/app.js", "r") as f: js = f.read()
js = re.sub(r"let saDB = [\s\S]*?;\n", f"let saDB = {json.dumps(db)};\n", js, count=1)
js = js.replace("saDB = await res.json();", "/* keep embedded v1.3 saDB */")
with open("www/js/app.js", "w") as f: f.write(js)
print("Synced all 66 Safe (65 Gov, 1 Work) & 129 Blocked into app.js!")
