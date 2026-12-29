with open("www/js/app.js", "r") as f: js = f.read()

clean_norm = """
function normalizeSA(raw) {
  let d = String(raw || '').replace(/[^0-9+]/g, '');
  if (d.startsWith('0027')) d = '+27' + d.slice(4);
  else if (d.startsWith('27') && d.length >= 11) d = '+' + d;
  else if (d.startsWith('0') && d.length === 10) d = '+27' + d.slice(1);
  return d;
}
"""
js = js.replace("function onContactPicked(", clean_norm + "\nfunction onContactPicked(")
with open("www/js/app.js", "w") as f: f.write(js)
print("Patched normalizeSA() cleanly!")
