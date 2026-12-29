package com.spamblock.sa;

import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Build;
import android.telecom.Call;
import android.telecom.CallScreeningService;
import org.json.JSONArray;
import org.json.JSONObject;

public class SaCallScreener extends CallScreeningService {
    private String normalizeSA(String raw) {
        if (raw == null) return "";
        String d = raw.replaceAll("[^0-9+]", "");
        if (d.startsWith("0027")) return "+27" + d.substring(4);
        if (d.startsWith("27") && d.length() >= 11) return "+" + d;
        if (d.startsWith("0") && d.length() == 10) return "+27" + d.substring(1);
        return d;
    }

    @Override
    public void onScreenCall(Call.Details details) {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q && details.getCallDirection() != Call.Details.DIRECTION_INCOMING) {
            respondToCall(details, new CallResponse.Builder().build());
            return;
        }
        Uri handle = details.getHandle();
        String num = normalizeSA(handle != null ? Uri.decode(handle.getSchemeSpecificPart()) : "");
        SharedPreferences p = getSharedPreferences("SpamBlockPrefs", MODE_PRIVATE);

        try {
            JSONArray safe = new JSONArray(p.getString("safe_list", "[]"));
            for (int i = 0; i < safe.length(); i++) {
                if (num.equals(safe.getString(i))) {
                    respondToCall(details, new CallResponse.Builder().build());
                    return;
                }
            }

            JSONObject rules = new JSONObject(p.getString("rules", "{}"));
            boolean block = (num.isEmpty() && rules.optBoolean("privateNum", false)) ||
                            ((num.startsWith("+2787") || num.startsWith("+27860")) && rules.optBoolean("voip087", true)) ||
                            (num.startsWith("+2710") && rules.optBoolean("jhb010", false)) ||
                            (!num.isEmpty() && !num.startsWith("+27") && num.startsWith("+") && rules.optBoolean("intl", true));

            JSONArray spam = new JSONArray(p.getString("spam_list", "[]"));
            String trunk = num.length() >= 9 ? num.substring(0, 9) : "";
            for (int i = 0; i < spam.length(); i++) {
                String s = spam.getString(i);
                if (num.equals(s) || (s.endsWith("*") && num.startsWith(s.substring(0, s.length() - 1)))) { block = true; break; }
                if (!trunk.isEmpty() && s.startsWith(trunk) && !num.equals(s)) p.edit().putString("last_fishy", num).apply();
            }

            if (block) {
                p.edit().putString("last_blocked", num.isEmpty() ? "Private / Unknown" : num)
                        .putInt("blocked_count", p.getInt("blocked_count", 0) + 1).apply();
                respondToCall(details, new CallResponse.Builder().setDisallowCall(true).setRejectCall(true).setSkipNotification(true).build());
                return;
            }
        } catch (Exception ignored) {}

        respondToCall(details, new CallResponse.Builder().build());
    }
}
