import json

# 1. Update header & title in index.html
with open("www/index.html", "r") as f: html = f.read()
html = html.replace("<title>SpamBlock SA</title>", "<title>SpamBlockSA</title>")
html = html.replace("<header>My protection</header>", "<header>SpamBlockSA</header>")
with open("www/index.html", "w") as f: f.write(html)

# 2. Bump APK version to 1.3 in AndroidManifest.xml
with open("android/AndroidManifest.xml", "r") as f: mf = f.read()
mf = mf.replace('android:versionCode="1" android:versionName="1.0"', 'android:versionCode="3" android:versionName="1.3"')
mf = mf.replace('android:label="SpamBlock SA"', 'android:label="SpamBlockSA"')
with open("android/AndroidManifest.xml", "w") as f: f.write(mf)

# 3. Merge Copilot's verified GCIS Safe Numbers into sa_spam_db.json
with open("www/data/sa_spam_db.json", "r") as f: db = json.load(f)
db["version"] = "1.3"
gcis = {
    "+27124730000": {"name": "GCIS National Office", "dept": "Gov • Landline"},
    "+27313016787": {"name": "GCIS KwaZulu-Natal Office", "dept": "Gov • Landline"},
    "+27313016788": {"name": "GCIS KwaZulu-Natal Office", "dept": "Gov • Landline"},
    "+27437222609": {"name": "GCIS Eastern Cape Office", "dept": "Gov • Landline"},
    "+27137532397": {"name": "GCIS Mpumalanga Office", "dept": "Gov • Landline"},
    "+27514484504": {"name": "GCIS Free State Office", "dept": "Gov • Landline"},
    "+27514484506": {"name": "GCIS Free State Office", "dept": "Gov • Landline"}
}
db["safe_whitelist"].update(gcis)
with open("www/data/sa_spam_db.json", "w") as f: json.dump(db, f, indent=2)

# 4. Pre-embed saDB in app.js so Safe List renders offline inside Android WebView
with open("www/js/app.js", "r") as f: js = f.read()
js = js.replace("let saDB = { high_risk_prefixes: [], known_numbers: {}, safe_whitelist: {} };",
                "let saDB = " + json.dumps(db) + ";")
with open("www/js/app.js", "w") as f: f.write(js)

print("Updated title to SpamBlockSA, bumped to v1.3, and added 7 GCIS numbers!")
