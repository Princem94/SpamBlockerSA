package com.spamblock.sa;
import android.app.Activity;
import android.app.role.RoleManager;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Bundle;
import android.webkit.*;

public class MainActivity extends Activity {
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().setStatusBarColor(0xFF1F2235);
        WebView wv = new WebView(this);
        WebSettings ws = wv.getSettings();
        ws.setJavaScriptEnabled(true);
        ws.setDomStorageEnabled(true);
        ws.setAllowFileAccessFromFileURLs(true);
        wv.addJavascriptInterface(new Object() {
            @JavascriptInterface
            public void syncRules(String json) {
                getSharedPreferences("spamblock", MODE_PRIVATE).edit().putString("rules", json).apply();
            }
        }, "AndroidBridge");
        wv.loadUrl("file:///android_asset/www/index.html");
        setContentView(wv);
        requestPermissions(new String[]{"android.permission.READ_CONTACTS"}, 101);
        if (!android.provider.Settings.canDrawOverlays(this)) {
            startActivity(new Intent(android.provider.Settings.ACTION_MANAGE_OVERLAY_PERMISSION,
                android.net.Uri.parse("package:" + getPackageName())));
        }
        RoleManager rm = (RoleManager) getSystemService(ROLE_SERVICE);
        if (rm != null && !rm.isRoleHeld(RoleManager.ROLE_CALL_SCREENING)) {
            startActivityForResult(rm.createRequestRoleIntent(RoleManager.ROLE_CALL_SCREENING), 102);
        }
    }
}