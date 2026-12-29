package com.spamblock.sa;

import android.content.*;
import android.os.Build;
import android.telecom.TelecomManager;
import android.telephony.TelephonyManager;
import org.json.*;

public class CallReceiver extends BroadcastReceiver {
    private static String norm(String raw) {
        if (raw == null) return "";
        String d = raw.replaceAll("[^0-9+]", "");
        if (d.startsWith("0027")) return "+27" + d.substring(4);
        if (d.startsWith("27") && d.length() >= 11) return "+" + d;
        if (d.startsWith("0") && d.length() == 10) return "+27" + d.substring(1);
        return d;
    }

    @Override
    public void onReceive(Context ctx, Intent intent) {
        if (!TelephonyManager.ACTION_PHONE_STATE_CHANGED.equals(intent.getAction())) return;
        if (!TelephonyManager.EXTRA_STATE_RINGING.equals(intent.getStringExtra(TelephonyManager.EXTRA_STATE))) return;
        String raw = intent.getStringExtra(TelephonyManager.EXTRA_INCOMING_NUMBER);
        String num = norm(raw);
        if (num.isEmpty()) return;

        SharedPreferences p = ctx.getSharedPreferences("SpamBlockPrefs", Context.MODE_PRIVATE);
        try {
            JSONArray safe = new JSONArray(p.getString("safe_list", "[]"));
            for (int i = 0; i < safe.length(); i++) if (num.equals(safe.getString(i))) return;

            boolean block = false;
            String reason = "Blocked Spam Number";
            JSONArray spam = new JSONArray(p.getString("spam_list", "[]"));
            for (int i = 0; i < spam.length(); i++) {
                String s = spam.getString(i);
                if (num.equals(s) || (s.endsWith("*") && num.startsWith(s.replace("*", "")))) { block = true; break; }
            }
            JSONObject rules = new JSONObject(p.getString("rules", "{}"));
            if (!block && rules.optBoolean("voip", true) && (num.startsWith("+2787") || num.startsWith("+27860") || num.startsWith("+27861") || num.startsWith("+2710"))) {
                block = true; reason = "SA VoIP / Call Centre Trunk";
            }
            if (block && Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                TelecomManager tm = (TelecomManager) ctx.getSystemService(Context.TELECOM_SERVICE);
                if (tm != null) tm.endCall();
                Intent al = new Intent(ctx, SpamAlertActivity.class); al.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK); al.putExtra("num", num); al.putExtra("reason", reason); try { ctx.startActivity(al); } catch (Exception ignored) {}
                p.edit().putString("last_blocked", num + "|" + reason).putInt("blocked_count", p.getInt("blocked_count", 0) + 1).apply();
            }
        } catch (Exception ignored) {}
    }
}
