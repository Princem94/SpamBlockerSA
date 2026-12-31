package com.spamblock.sa;

import android.content.*;
import android.net.Uri;
import android.os.Build;
import android.telecom.*;
import org.json.*;

public class SaCallScreener extends CallScreeningService {
    public static String normalizeSA(String raw) {
        if (raw == null) return "";
        String d = Uri.decode(raw).replaceAll("[^0-9+]", "");
        if (d.startsWith("0027")) return "+27" + d.substring(4);
        if (d.startsWith("27") && d.length() >= 11) return "+" + d;
        if (d.startsWith("0") && d.length() == 10) return "+27" + d.substring(1);
        return d;
    }

    public static String evaluate(Context ctx, String rawHandle) {
        SharedPreferences p = ctx.getSharedPreferences("SpamBlockPrefs", MODE_PRIVATE);
        JSONObject rules;
        try { rules = new JSONObject(p.getString("rules", "{}")); } catch (Exception e) { rules = new JSONObject(); }
        if ("Off".equalsIgnoreCase(rules.optString("level", "Max"))) return null;

        String num = normalizeSA(rawHandle);
        if (num.isEmpty()) return rules.optBoolean("blockHidden", false) ? "Hidden / Private Number" : null;

        try {
            JSONArray safe = new JSONArray(p.getString("safe_list", "[]"));
            for (int i = 0; i < safe.length(); i++) if (num.equals(normalizeSA(safe.optString(i)))) return null;
        } catch (Exception ignored) {}

        try {
            JSONArray spam = new JSONArray(p.getString("spam_list", "[]"));
            for (int i = 0; i < spam.length(); i++) {
                String s = normalizeSA(spam.optString(i));
                if (s.isEmpty()) continue;
                if (num.equals(s) || (s.endsWith("*") && num.startsWith(s.substring(0, s.length() - 1)))) return "Blacklisted Spam Number";
            }
        } catch (Exception ignored) {}

        if (rules.optBoolean("voip087", true) && (num.startsWith("+2787") || num.startsWith("+27860") || num.startsWith("+27861"))) return "SA VoIP / Call Centre Trunk";
        if (rules.optBoolean("jhb010", false) && num.startsWith("+2710")) return "JHB 010 Telemarketing Trunk";
        if (rules.optBoolean("blockForeign", false) && num.startsWith("+") && !num.startsWith("+27")) return "Foreign Caller (Non +27)";
        return null;
    }

    public static void recordAndAlert(Context ctx, String num, String reason) {
        SharedPreferences p = ctx.getSharedPreferences("SpamBlockPrefs", MODE_PRIVATE);
        long now = System.currentTimeMillis();
        if (now - p.getLong("last_block_ts", 0L) > 5000L) {
            p.edit().putString("last_blocked", (num.isEmpty() ? "Private Number" : num) + "|" + reason)
             .putInt("blocked_count", p.getInt("blocked_count", 0) + 1).putLong("last_block_ts", now).apply();
        }
        Intent al = new Intent(ctx, SpamAlertActivity.class);
        al.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP | Intent.FLAG_ACTIVITY_NO_USER_ACTION);
        al.putExtra("num", num.isEmpty() ? "Private Number" : num);
        al.putExtra("reason", reason);
        try { ctx.startActivity(al); } catch (Exception ignored) {}
    }

    @Override
    public void onScreenCall(Call.Details details) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.Q) return;
        String raw = details.getHandle() != null ? details.getHandle().getSchemeSpecificPart() : "";
        String reason = evaluate(this, raw);
        CallResponse.Builder res = new CallResponse.Builder();
        if (reason != null) {
            res.setDisallowCall(true).setRejectCall(true).setSkipNotification(true);
            recordAndAlert(this, normalizeSA(raw), reason);
        }
        respondToCall(details, res.build());
    }
}
