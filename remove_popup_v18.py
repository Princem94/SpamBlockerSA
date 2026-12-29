import re
with open("www/index.html", "r") as f: html = f.read()
html = re.sub(r'<div[^>]*id="card-popup".*?</div>\s*</div>', '', html, flags=re.S)
html = html.replace('grid-template-columns:1fr 1fr;', 'grid-template-columns:1fr;')
html = html.replace('grid-template-columns: 1fr 1fr;', 'grid-template-columns: 1fr;')
with open("www/index.html", "w") as f: f.write(html)
