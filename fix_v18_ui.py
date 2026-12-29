with open("www/index.html", "r") as f: html = f.read()

html = html.replace('class="style-card active"', 'class="style-card"')
html = html.replace('onclick="setDisplayStyle(\'fullscreen\')"', 'id="card-fullscreen" onclick="setDisplayStyle(\'fullscreen\')"')
html = html.replace('onclick="setDisplayStyle(\'popup\')"', 'id="card-popup" onclick="setDisplayStyle(\'popup\')"')
with open("www/index.html", "w") as f: f.write(html)

with open("www/js/app.js", "r") as f: js = f.read()

fix_js = """
window.setDisplayStyle = function(mode) {
  state.displayStyle = mode || 'fullscreen';
  document.querySelectorAll('.style-card').forEach(el => el.classList.remove('active'));
  const target = document.getElementById('card-' + state.displayStyle) || document.querySelectorAll('.style-card')[state.displayStyle === 'popup' ? 1 : 0];
  if (target) {
    target.classList.add('active');
    target.style.borderColor = '#E3A419';
  }
  document.querySelectorAll('.style-card').forEach(el => {
    if (el !== target) el.style.borderColor = 'rgba(255,255,255,0.08)';
  });
  if (typeof saveState === 'function') saveState();
};

window.addEventListener('DOMContentLoaded', () => {
  setDisplayStyle(state.displayStyle === 'popup' ? 'popup' : 'fullscreen');
});
"""
with open("www/js/app.js", "w") as f: f.write(js + "\n" + fix_js.strip() + "\n")
print("Step 1 OK: Full Screen set as default with live DOM border sync!")
