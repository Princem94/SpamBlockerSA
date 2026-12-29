import json, re

with open("www/data/sa_spam_db.json", "r") as f: db = json.load(f)

raw_gov = [
    ("Presidential Hotline", ["17737"]),
    ("SARS (Tax & Fraud)", ["0800 00 72 77", "0800 00 28 70", "0800 12 12 19"]),
    ("Dept of Home Affairs", ["0800 601 190", "0800 204 476", "012 432 6635", "021 469 6507"]),
    ("SAPS & Crime Stop", ["08600 10111", "012 353 6111", "0800 333 177"]),
    ("National Dept of Health", ["0800 012 322", "0800 029 999", "012 395 8000", "012 395 8086", "012 395 9206", "012 395 9150"]),
    ("DPSA (Public Service)", ["012 336 1000", "012 336 1241", "012 336 1072", "012 336 1199", "021 467 5120"]),
    ("Dept of Basic Education", ["0800 202 933", "012 357 3000"]),
    ("Dept of Transport", ["012 309 3000", "012 309 3380", "012 309 3925", "012 309 3522"]),
    ("Dept of Justice", ["080 122 9017", "012 315 1111", "012 315 1730", "012 357 8544"]),
    ("DWYPD (Women & Youth)", ["012 359 0000", "012 359 0011", "012 359 0013", "012 359 0277"]),
    ("Small Business Dev (DSBD)", ["0860 663 7867", "0861 843 384"]),
    ("Dept of Water & Sanitation", ["0800 200 200"]),
    ("Dept of Human Settlements", ["0800 146 873", "012 421 1915", "0800 204 401"]),
    ("Environmental Affairs", ["086 111 2468", "0800 116 110", "0800 205 005"]),
    ("dtic (Trade & Industry)", ["+27 12 394 9500"]),
    ("Agriculture & Land Reform", ["012 319 6000", "021 809 1600", "012 319 6214"]),
    ("Sport, Arts & Culture", ["+27 12 441 3000", "+27 12 441 3014"]),
    ("GEPF (Govt Pensions)", ["0800 117 669", "0800 43 43 73"]),
    ("SASSA & Fraud Hotline", ["0800 601 011"]),
    ("Public Protector SA", ["0800 112 040"])
]

for dept, nums in raw_gov:
    for n in nums:
        clean = re.sub(r"[^0-9+]", "", n)
        if clean.startswith("0"): clean = "+27" + clean[1:]
        db["safe_whitelist"][clean] = {"name": dept, "dept": "Verified Gov"}

with open("www/data/sa_spam_db.json", "w") as f: json.dump(db, f, indent=2)
with open("www/js/app.js", "r") as f: js = f.read()
js = re.sub(r"let saDB = \{.*?\};", lambda m: "let saDB = " + json.dumps(db) + ";", js, count=1, flags=re.S)
with open("www/js/app.js", "w") as f: f.write(js)

print(f"Compiled {len(db['safe_whitelist'])} verified SA Government numbers into Safe List!")
