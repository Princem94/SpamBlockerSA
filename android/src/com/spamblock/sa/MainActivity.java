package com.spamblock.sa;

import android.app.Activity;
import android.app.role.RoleManager;
import android.content.*;
import android.database.Cursor;
import android.net.Uri;
import android.os.*;
import android.provider.ContactsContract;
import android.webkit.*;

public class MainActivity extends Activity {
    private WebView webView;

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        webView = new WebView(this);
        WebSettings ws = webView.getSettings();
        ws.setJavaScriptEnabled(true);
        ws.setDomStorageEnabled(true);
        ws.setAllowFileAccess(true);
        webView.addJavascriptInterface(new Bridge(this), "AndroidBridge");
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public void onPageFinished(WebView view, String url) {
                SharedPreferences p = getSharedPreferences("SpamBlockPrefs", MODE_PRIVATE);
                String fishy = p.getString("last_fishy", "");
                if (!fishy.isEmpty()) {
                    view.evaluateJavascript("if(window.flagFishyCaller) flagFishyCaller('" + fishy + "');", null);
                    p.edit().remove("last_fishy").apply();
                }
            }
        });
        setContentView(webView);
        webView.loadUrl("file:///android_asset/www/index.html");
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
            RoleManager rm = (RoleManager) getSystemService(Context.ROLE_SERVICE);
            if (rm != null && rm.isRoleAvailable(RoleManager.ROLE_CALL_SCREENING) && !rm.isRoleHeld(RoleManager.ROLE_CALL_SCREENING)) {
                startActivityForResult(rm.createRequestRoleIntent(RoleManager.ROLE_CALL_SCREENING), 101);
            }
        }
    }

    @Override
    protected void onActivityResult(int req, int res, Intent data) {
        super.onActivityResult(req, res, data);
        if (req == 202 && res == RESULT_OK && data != null && data.getData() != null) {
            try (Cursor c = getContentResolver().query(data.getData(),
                    new String[]{ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME, ContactsContract.CommonDataKinds.Phone.NUMBER},
                    null, null, null)) {
                if (c != null && c.moveToFirst()) {
                    String name = c.getString(0).replace("'", "\\'");
                    String num = c.getString(1).replace("'", "\\'");
                    webView.evaluateJavascript("if(window.onContactPicked) onContactPicked('" + name + "','" + num + "');", null);
                }
            } catch (Exception ignored) {}
        }
    }

    public class Bridge {
        private final Context ctx;
        Bridge(Context c) { this.ctx = c; }

        @JavascriptInterface
        public void syncLists(String safeJson, String spamJson, String rulesJson) {
            ctx.getSharedPreferences("SpamBlockPrefs", MODE_PRIVATE).edit()
                .putString("safe_list", safeJson).putString("spam_list", spamJson).putString("rules", rulesJson).apply();
        }

        @JavascriptInterface
        public void pickContact() {
            startActivityForResult(new Intent(Intent.ACTION_PICK, ContactsContract.CommonDataKinds.Phone.CONTENT_URI), 202);
        }

        @JavascriptInterface
        public String getLastBlocked() {
            return ctx.getSharedPreferences("SpamBlockPrefs", MODE_PRIVATE).getString("last_blocked", "");
        }
    }
}
