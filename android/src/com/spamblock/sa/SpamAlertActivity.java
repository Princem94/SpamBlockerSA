package com.spamblock.sa;

import android.app.Activity;
import android.graphics.Color;
import android.os.*;
import android.view.*;
import android.widget.*;

public class SpamAlertActivity extends Activity {
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O_MR1) {
            setShowWhenLocked(true);
            setTurnScreenOn(true);
        }
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setGravity(Gravity.CENTER);
        root.setPadding(64, 64, 64, 64);
        root.setBackgroundColor(Color.parseColor("#171928"));

        TextView tag = new TextView(this);
        tag.setText("🚫 SPAMBLOCKSA AUTO-REJECTED");
        tag.setTextColor(Color.parseColor("#E3A419"));
        tag.setTextSize(14f);

        TextView num = new TextView(this);
        num.setText(getIntent().getStringExtra("num"));
        num.setTextColor(Color.WHITE);
        num.setTextSize(28f);
        num.setPadding(0, 24, 0, 12);

        TextView why = new TextView(this);
        why.setText(getIntent().getStringExtra("reason"));
        why.setTextColor(Color.parseColor("#A0A6C0"));
        why.setTextSize(16f);
        why.setPadding(0, 0, 0, 48);

        Button ok = new Button(this);
        ok.setText("Dismiss");
        ok.setBackgroundColor(Color.parseColor("#E3A419"));
        ok.setTextColor(Color.parseColor("#171928"));
        ok.setOnClickListener(v -> finish());

        root.addView(tag); root.addView(num); root.addView(why); root.addView(ok);
        setContentView(root);
        new Handler(Looper.getMainLooper()).postDelayed(this::finish, 6500);
    }
}
