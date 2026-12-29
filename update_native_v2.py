with open("android/src/com/spamblock/sa/MainActivity.java", "r") as f: mj = f.read()

old_bridge = """            @JavascriptInterface
            public void syncRules(String json) {
                getSharedPreferences("spamblock", MODE_PRIVATE).edit().putString("rules", json).apply();
            }"""

new_bridge = """            @JavascriptInterface
            public void syncRules(String json) {
                getSharedPreferences("spamblock", MODE_PRIVATE).edit().putString("rules", json).apply();
            }
            @JavascriptInterface
            public String getLastBlocked() {
                return getSharedPreferences("spamblock", MODE_PRIVATE).getString("last_blocked", "");
            }
            @JavascriptInterface
            public void testOverlay(String style) {
                SaCallScreener.showBannerStatic(MainActivity.this, "RCS Group Telemarketing", "+27 11 285 8000 • Suspected Spam", "full".equals(style));
            }"""

mj = mj.replace(old_bridge, new_bridge)
with open("android/src/com/spamblock/sa/MainActivity.java", "w") as f: f.write(mj)

with open("android/src/com/spamblock/sa/SaCallScreener.java", "r") as f: sj = f.read()
helper = """
    public static void showBannerStatic(android.content.Context ctx, String title, String sub, boolean fullScreen) {
        if (!android.provider.Settings.canDrawOverlays(ctx)) return;
        new android.os.Handler(android.os.Looper.getMainLooper()).post(() -> {
            try {
                android.view.WindowManager wm = (android.view.WindowManager) ctx.getSystemService(WINDOW_SERVICE);
                android.widget.LinearLayout box = new android.widget.LinearLayout(ctx);
                box.setOrientation(android.widget.LinearLayout.VERTICAL);
                box.setGravity(android.view.Gravity.CENTER);
                box.setBackgroundColor(fullScreen ? 0xF02B1520 : 0xFF1F2235);
                box.setPadding(48, fullScreen ? 140 : 38, 48, fullScreen ? 140 : 38);
                android.widget.TextView t1 = new android.widget.TextView(ctx);
                t1.setText("🛡️ " + title); t1.setTextColor(0xFFE3A419); t1.setTextSize(fullScreen ? 22f : 16f);
                android.widget.TextView t2 = new android.widget.TextView(ctx);
                t2.setText(sub + "\\n(Tap anywhere to dismiss)"); t2.setTextColor(0xFFF4F5F8); t2.setTextSize(14f);
                box.addView(t1); box.addView(t2);
                android.view.WindowManager.LayoutParams lp = new android.view.WindowManager.LayoutParams(
                    android.view.WindowManager.LayoutParams.MATCH_PARENT,
                    fullScreen ? android.view.WindowManager.LayoutParams.MATCH_PARENT : android.view.WindowManager.LayoutParams.WRAP_CONTENT,
                    android.view.WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
                    android.view.WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
                    android.graphics.PixelFormat.TRANSLUCENT);
                lp.gravity = fullScreen ? android.view.Gravity.CENTER : android.view.Gravity.TOP; lp.y = fullScreen ? 0 : 90;
                wm.addView(box, lp);
                box.setOnClickListener(v -> { try { wm.removeView(box); } catch (Exception ignored) {} });
                new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
                    try { wm.removeView(box); } catch (Exception ignored) {}
                }, 7000);
            } catch (Exception ignored) {}
        });
    }
"""
if "showBannerStatic" not in sj:
    sj = sj[:-1] + helper + "\n}"
    with open("android/src/com/spamblock/sa/SaCallScreener.java", "w") as f: f.write(sj)
print("Updated Java classes with Classic Popup, Full Screen & Preview bridge!")
