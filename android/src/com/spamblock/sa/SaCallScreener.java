package com.spamblock.sa;
import android.database.Cursor;
import android.net.Uri;
import android.provider.ContactsContract;
import android.telecom.*;
import org.json.*;

public class SaCallScreener extends CallScreeningService {
    private String normSA(String n) {
        if (n == null) return "";
        return n.replaceAll("[^0-9+]", "").replaceFirst("^0", "+27");
    }

    private boolean isContact(String num) {
        try (Cursor c = getContentResolver().query(
                Uri.withAppendedPath(ContactsContract.PhoneLookup.CONTENT_FILTER_URI, Uri.encode(num)),
                new String[]{ContactsContract.PhoneLookup._ID}, null, null, null)) {
            return c != null && c.moveToFirst();
        } catch (Exception e) { return false; }
    }

    @Override
    public void onScreenCall(Call.Details details) {
        String raw = details.getHandle() != null ? details.getHandle().getSchemeSpecificPart() : "";
        boolean block = shouldBlock(raw);
        CallResponse.Builder resp = new CallResponse.Builder();
        if (block) {
            resp.setDisallowCall(true).setRejectCall(true).setSkipCallLog(false).setSkipNotification(true);
        }
        if (!block && !isContact(normSA(raw))) showCallerBanner("SpamBlock SA • Caller ID", normSA(raw).isEmpty() ? "Private Number" : normSA(raw));
        respondToCall(details, resp.build());
    }

    private boolean shouldBlock(String raw) {
        try {
            String saved = getSharedPreferences("spamblock", MODE_PRIVATE).getString("rules", "");
            if (saved.isEmpty()) return false;
            JSONObject root = new JSONObject(saved);
            JSONObject state = root.getJSONObject("state");
            JSONObject db = root.getJSONObject("saDB");
            if ("Off".equals(state.optString("level"))) return false;

            JSONObject rules = state.optJSONObject("rules");
            String num = normSA(raw);
            if (num.isEmpty()) return rules != null && rules.optBoolean("blockHidden", true);
            if (db.optJSONObject("safe_whitelist") != null && db.getJSONObject("safe_whitelist").has(num)) return false;
            if (rules != null && rules.optBoolean("blockForeign", true) && num.startsWith("+") && !num.startsWith("+27")) return true;

            JSONArray bl = state.optJSONArray("blacklist");
            if (bl != null) {
                for (int i = 0; i < bl.length(); i++) {
                    JSONObject item = bl.getJSONObject(i);
                    String bRaw = item.optString("number");
                    if (bRaw.contains("*")) {
                        String p = normSA(bRaw.split("\\*")[0]);
                        if (!p.isEmpty() && num.startsWith(p)) return true;
                    }
                    String bNorm = normSA(bRaw);
                    if (item.optBoolean("ext") && bNorm.length() > 6 && num.startsWith(bNorm.substring(0, bNorm.length() - 3))) return true;
                    if (num.equals(bNorm)) return true;
                }
            }
            if (db.optJSONObject("known_numbers") != null && db.getJSONObject("known_numbers").has(num)) return true;
            if (rules != null && rules.optBoolean("contactsOnly", false) && !isContact(num)) return true;
            JSONArray prefs = db.optJSONArray("high_risk_prefixes");
            if (prefs != null) {
                for (int i = 0; i < prefs.length(); i++) {
                    if (num.startsWith(prefs.getJSONObject(i).getString("prefix"))) return true;
                }
            }
        } catch (Exception ignored) {}
        return false;
    }

    private void showCallerBanner(String title, String sub) {
        if (!android.provider.Settings.canDrawOverlays(this)) return;
        new android.os.Handler(android.os.Looper.getMainLooper()).post(() -> {
            try {
                android.view.WindowManager wm = (android.view.WindowManager) getSystemService(WINDOW_SERVICE);
                android.widget.LinearLayout box = new android.widget.LinearLayout(this);
                box.setOrientation(android.widget.LinearLayout.VERTICAL);
                box.setBackgroundColor(0xFF1F2235);
                box.setPadding(44, 34, 44, 34);
                android.widget.TextView t1 = new android.widget.TextView(this);
                t1.setText("🛡️ " + title); t1.setTextColor(0xFFE3A419); t1.setTextSize(16f);
                android.widget.TextView t2 = new android.widget.TextView(this);
                t2.setText(sub); t2.setTextColor(0xFFF4F5F8); t2.setTextSize(13f);
                box.addView(t1); box.addView(t2);
                android.view.WindowManager.LayoutParams lp = new android.view.WindowManager.LayoutParams(
                    android.view.WindowManager.LayoutParams.MATCH_PARENT,
                    android.view.WindowManager.LayoutParams.WRAP_CONTENT,
                    android.view.WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
                    android.view.WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
                    android.graphics.PixelFormat.TRANSLUCENT);
                lp.gravity = android.view.Gravity.TOP; lp.y = 90;
                wm.addView(box, lp);
                box.setOnClickListener(v -> { try { wm.removeView(box); } catch (Exception ignored) {} });
                new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
                    try { wm.removeView(box); } catch (Exception ignored) {}
                }, 8000);
            } catch (Exception ignored) {}
        });
    }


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
                t2.setText(sub + "\n(Tap anywhere to dismiss)"); t2.setTextColor(0xFFF4F5F8); t2.setTextSize(14f);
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

}