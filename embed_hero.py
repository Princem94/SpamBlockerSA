with open("www/index.html", "r") as f:
    html = f.read()

old_card = """    <div class="card" style="background:linear-gradient(145deg,#3A1D28,#282C44); border:1px solid rgba(224,82,99,0.35);">
      <div style="display:flex; justify-content:space-between; align-items:center;">"""

new_card = """    <div class="card" style="background:linear-gradient(145deg,#3A1D28,#282C44); border:1px solid rgba(224,82,99,0.35); overflow:hidden;">
      <img src="icons/blocked_hero.jpg" alt="Blocked Spam Preview" style="width:100%; height:140px; object-fit:cover; border-radius:10px; margin-bottom:10px; border:1px solid rgba(255,255,255,0.08);" />
      <div style="display:flex; justify-content:space-between; align-items:center;">"""

html = html.replace(old_card, new_card)
with open("www/index.html", "w") as f:
    f.write(html)

with open("www/css/style.css", "a") as f:
    f.write("\nheader { padding-top: 24px; }\n")

print("Moved blocked_hero.jpg to www/icons/ and embedded in index.html!")
