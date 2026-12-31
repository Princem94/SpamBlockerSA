package com.spamblock.sa;

import android.Manifest;
import android.app.Activity;
import android.app.role.RoleManager;
import android.content.*;
import android.content.pm.PackageManager;
import android.database.Cursor;
import android.net.Uri;
import android.os.*;
import android.provider.*;
import android.webkit.*;
import org.json.*;
import java.util.*;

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
        // Required so app.js can XHR the bundled data/sa_spam_db.json from file:///android_asset
        ws.setAllowFileAccessFromFileURLs(true);
        webView.addJavascriptInterface(new Bridge(this), "AndroidBridge");
        setContentView(webView);
        webView.loadUrl("file:///android_asset/www/index.html");
        ensurePermissionsAndRole();
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (webView != null) {
            webView.post(() -> webView.evaluateJavascript("if(window.onNativeResume) onNativeResume();", null));
        }
    }

    private void ensurePermissionsAndRole() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
            String[] req = {Manifest.permission.READ_CONTACTS, Manifest.permission.READ_PHONE_STATE,
                            Manifest.permission.READ_CALL_LOG, Manifest.permission.ANSWER_PHONE_CALLS};
            List<String> missing = new ArrayList<>();
            for (String p : req) if (checkSelfPermission(p) != PackageManager.PERMISSION_GRANTED) missing.add(p);
            if (!missing.isEmpty()) requestPermissions(missing.toArray(new String[0]), 303);
        }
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
                    new String[]{ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME, ContactsContract.CommonDataKinds.Phone.NUMBER}, null, null, null)) {
                if (c != null && c.moveToFirst()) {
                    String name = (c.getString(0) != null ? c.getString(0) : "").replace("\\", "\\\\").replace("'", "\\'");
                    String num = (c.getString(1) != null ? c.getString(1) : "").replace("\\", "\\\\").replace("'", "\\'");
                    webView.post(() -> webView.evaluateJavascript("if(window.onContactPicked) onContactPicked('" + name + "','" + num + "');", null));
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
                .putString("safe_list", safeJson != null ? safeJson : "[]")
                .putString("spam_list", spamJson != null ? spamJson : "[]")
                .putString("rules", rulesJson != null ? rulesJson : "{}").apply();
        }

        @JavascriptInterface
        public boolean isScreeningActive() {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                RoleManager rm = (RoleManager) ctx.getSystemService(Context.ROLE_SERVICE);
                return rm != null && rm.isRoleHeld(RoleManager.ROLE_CALL_SCREENING);
            }
            return false;
        }

        @JavascriptInterface
        public void requestOverlay() {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M && !Settings.canDrawOverlays(ctx)) {
                Intent i = new Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:" + ctx.getPackageName()));
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
                ctx.startActivity(i);
            }
        }

        @JavascriptInterface
        public String getLastBlocked() {
            SharedPreferences p = ctx.getSharedPreferences("SpamBlockPrefs", MODE_PRIVATE);
            return p.getString("last_blocked", "") + "#" + p.getInt("blocked_count", 0);
        }

        @JavascriptInterface
        public void pickContact() {
            startActivityForResult(new Intent(Intent.ACTION_PICK, ContactsContract.CommonDataKinds.Phone.CONTENT_URI), 202);
        }

        @JavascriptInterface
        public String getAllContacts() {
            JSONArray arr = new JSONArray();
            try (Cursor c = getContentResolver().query(ContactsContract.CommonDataKinds.Phone.CONTENT_URI,
                    new String[]{ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME, ContactsContract.CommonDataKinds.Phone.NUMBER},
                    null, null, ContactsContract.CommonDataKinds.Phone.DISPLAY_NAME + " ASC")) {
                while (c != null && c.moveToNext()) {
                    JSONObject o = new JSONObject();
                    o.put("name", c.getString(0) != null ? c.getString(0) : "Unknown");
                    o.put("num", c.getString(1) != null ? c.getString(1) : "");
                    arr.put(o);
                }
            } catch (Exception ignored) {}
            return arr.toString();
        }
    }
}
