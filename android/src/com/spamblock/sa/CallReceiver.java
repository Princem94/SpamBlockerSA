package com.spamblock.sa;

import android.content.*;
import android.os.Build;
import android.telecom.TelecomManager;
import android.telephony.TelephonyManager;

public class CallReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context ctx, Intent intent) {
        if (!TelephonyManager.ACTION_PHONE_STATE_CHANGED.equals(intent.getAction())) return;
        if (!TelephonyManager.EXTRA_STATE_RINGING.equals(intent.getStringExtra(TelephonyManager.EXTRA_STATE))) return;
        String raw = intent.getStringExtra(TelephonyManager.EXTRA_INCOMING_NUMBER);
        if (raw == null || raw.isEmpty()) return;

        String reason = SaCallScreener.evaluate(ctx, raw);
        if (reason != null) {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
                try {
                    TelecomManager tm = (TelecomManager) ctx.getSystemService(Context.TELECOM_SERVICE);
                    if (tm != null) tm.endCall();
                } catch (Exception ignored) {}
            }
            SaCallScreener.recordAndAlert(ctx, SaCallScreener.normalizeSA(raw), reason);
        }
    }
}
