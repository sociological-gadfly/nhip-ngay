package vn.nhip.ngay;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.content.ComponentName;
import android.content.ContentUris;
import android.content.ContentValues;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.content.res.Configuration;
import android.database.Cursor;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.provider.CalendarContract.Calendars;
import android.provider.CalendarContract.Events;
import android.provider.CalendarContract.Instances;
import android.provider.CalendarContract.Reminders;
import android.provider.Settings;
import android.util.Log;
import android.view.View;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.lang.ref.WeakReference;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.TimeZone;

public class Main extends Activity {
    private static final String BELL = "android.permission.POST_NOTIFICATIONS";
    private static WeakReference<Main> shown = new WeakReference<Main>(null);
    private WebView web;
    private static final String FINE = "android.permission.ACCESS_FINE_LOCATION", COARSE = "android.permission.ACCESS_COARSE_LOCATION";
    private static final int WHERE = 61;
    private boolean finding;

    private void here(final String json) {
        finding = false;
        if (web != null) web.evaluateJavascript("window.__here&&window.__here(" + org.json.JSONObject.quote(json) + ")", null);
    }

    private void find() {
        if (finding) return;
        finding = true;
        final android.location.LocationManager m = (android.location.LocationManager) getSystemService(LOCATION_SERVICE);
        final android.location.LocationListener l = new android.location.LocationListener() {
            public void onLocationChanged(android.location.Location at) {
                m.removeUpdates(this);
                if (finding) here("{\"la\":" + at.getLatitude() + ",\"ln\":" + at.getLongitude() + "}");
            }
            public void onStatusChanged(String p, int s, android.os.Bundle b) { }
            public void onProviderEnabled(String p) { }
            public void onProviderDisabled(String p) { }
        };
        boolean asked = false;
        try {
            for (String p : new String[] { "network", "gps" })
                if (m.isProviderEnabled(p)) { m.requestSingleUpdate(p, l, getMainLooper()); asked = true; }
        } catch (SecurityException | IllegalArgumentException e) { Log.w("nhip", e); }
        if (!asked) { here("{\"why\":\"off\"}"); return; }
        web.postDelayed(new Runnable() {
            public void run() { if (finding) { m.removeUpdates(l); here("{}"); } }
        }, 20000);
    }

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        web = new WebView(this);
        web.setBackgroundColor(getResources().getColor(R.color.ground, getTheme()));
        web.getSettings().setJavaScriptEnabled(true);
        web.getSettings().setDomStorageEnabled(true);
        web.addJavascriptInterface(new Bridge(), "Native");
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, String url) { return !url.startsWith("file:///android_asset/"); }
        });
        web.getSettings().setBlockNetworkLoads(true); // the page itself never goes online
        setContentView(web);
        if (b == null) take(getIntent());
        show();
    }

    @Override protected void onNewIntent(Intent i) { super.onNewIntent(i); take(i); }

    /** Text shared from another app waits here until the page asks for it. */
    private void take(Intent i) {
        if (i == null || !Intent.ACTION_SEND.equals(i.getAction()) || (i.getFlags() & Intent.FLAG_ACTIVITY_LAUNCHED_FROM_HISTORY) != 0) return;
        CharSequence s = i.getCharSequenceExtra(Intent.EXTRA_TEXT);
        if (s == null) return;
        String old = Keep.box(this).getString("shared", ""), all = (old.isEmpty() ? "" : old + "\n") + s;
        Keep.box(this).edit().putString("shared", all.length() > 8000 ? all.substring(0, 8000) : all).commit();
    }

    private void show() {
        String html = Fresh.page(this);
        if (html == null) web.loadUrl("file:///android_asset/index.html");
        else web.loadDataWithBaseURL("file:///android_asset/index.html", html, "text/html", "UTF-8", null);
    }

    private void js(final String call) {
        runOnUiThread(new Runnable() {
            @Override public void run() { if (web != null) web.evaluateJavascript("window." + call + "&&window." + call + "()", null); }
        });
    }

    /** Something was marked done from outside while the app is open. */
    static void nudge() {
        Main m = shown.get();
        if (m != null) m.js("__resume");
    }

    /** Back goes one view back inside the page, and leaves the app only when the page has nowhere to go. */
    @Override public void onBackPressed() {
        if (web == null) { finish(); return; }
        web.evaluateJavascript("!!(window.__back&&window.__back())", new android.webkit.ValueCallback<String>() {
            @Override public void onReceiveValue(String went) { if (!"true".equals(went)) moveTaskToBack(true); }
        });
    }

    @Override protected void onResume() { super.onResume(); shown = new WeakReference<Main>(this); web.onResume(); js("__resume"); }

    @Override protected void onPause() { js("__pause"); shown.clear(); super.onPause(); }

    @Override protected void onDestroy() { if (web != null) { web.destroy(); web = null; } super.onDestroy(); }

    @Override public void onRequestPermissionsResult(int code, String[] names, int[] grants) {
        if (code == WHERE) {
            boolean yes = false;
            for (int g : grants) yes |= g == 0;
            if (yes) find(); else here("{\"why\":\"off\"}");
            return;
        }
        if (code == 1 && grants.length > 0 && grants[0] != PackageManager.PERMISSION_GRANTED && !shouldShowRequestPermissionRationale(names[0])) settings();
        js("__perm");
    }

    private void settings() {
        startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", getPackageName(), null)));
    }

    private boolean bellOn() {
        try {
            return (Boolean) NotificationManager.class.getMethod("areNotificationsEnabled").invoke(getSystemService(NOTIFICATION_SERVICE));
        } catch (Exception e) { return true; }
    }

    private boolean calendarOn() { return checkSelfPermission(Manifest.permission.READ_CALENDAR) == PackageManager.PERMISSION_GRANTED; }

    private boolean writeOn() { return checkSelfPermission(Manifest.permission.WRITE_CALENDAR) == PackageManager.PERMISSION_GRANTED; }

    /** What the page may call. */
    public final class Bridge {
        private final Context c = getApplicationContext();

        @JavascriptInterface public String load() { return Keep.box(c).getString("store", "{}"); }

        @JavascriptInterface public void save(String json) { Keep.box(c).edit().putString("store", json).commit(); }

        @JavascriptInterface public void remind(String json) {
            Keep.ring(c); // first what the old list still owes
            Keep.box(c).edit().putString("remind", json).commit();
            Keep.arm(c);
        }

        @JavascriptInterface public void widget(String json) {
            Keep.box(c).edit().putString("widget", json).commit();
            Keep.draw(c);
            Keep.arm(c);
        }

        @JavascriptInterface public String taken() {
            synchronized (Keep.class) {
                String s = Keep.box(c).getString("taken", "[]");
                Keep.box(c).edit().remove("taken").commit();
                return s;
            }
        }

        @JavascriptInterface public String state() {
            try { return new JSONObject().put("bell", bellOn()).put("cal", calendarOn()).put("calw", calendarOn() && writeOn()).put("use", Gate.canSee(c)).put("over", Gate.canCover(c)).put("gate", Gate.wanted(c)).toString(); } catch (JSONException e) { return "{}"; }
        }

        @JavascriptInterface public String apps() { return Gate.apps(c).toString(); }

        @JavascriptInterface public void block(String pkg, boolean on) { Gate.block(c, pkg, on); Gate.sync(c); }

        @JavascriptInterface public void gate(boolean on) { Keep.box(c).edit().putBoolean("gate", on).commit(); Gate.sync(c); }

        @JavascriptInterface public void askUse() { page(Settings.ACTION_USAGE_ACCESS_SETTINGS); }

        @JavascriptInterface public void askOver() { page(Settings.ACTION_MANAGE_OVERLAY_PERMISSION); }

        @JavascriptInterface public void info() {
            runOnUiThread(new Runnable() { @Override public void run() { settings(); } });
        }

        /** The phone's own page for a switch: this app's line in it where the phone allows, else the list. */
        private void page(final String action) {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    try { startActivity(new Intent(action, Uri.fromParts("package", getPackageName(), null))); } catch (RuntimeException e) {
                        try { startActivity(new Intent(action)); } catch (RuntimeException e2) { settings(); }
                    }
                }
            });
        }

        /** Hands a prompt to whichever app she picks. */
        @JavascriptInterface public void share(final String text) {
            runOnUiThread(new Runnable() {
                @Override public void run() { startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, text), "Send to")); }
            });
        }

        /** Text shared to this app, once. */
        @JavascriptInterface public String shared() {
            String s = Keep.box(c).getString("shared", "");
            if (!s.isEmpty()) Keep.box(c).edit().remove("shared").commit();
            return s;
        }

        /** Where the phone is, once, only when the page's button asks. The page keeps it in memory. */
        @JavascriptInterface public void locate() {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    if (checkSelfPermission(FINE) != 0 && checkSelfPermission(COARSE) != 0) requestPermissions(new String[] { FINE, COARSE }, WHERE);
                    else find();
                }
            });
        }

        /** Opens a page in whichever app the phone uses for it. */
        @JavascriptInterface public void open(final String url) {
            if (!url.startsWith("https://")) return;
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(url))); } catch (android.content.ActivityNotFoundException e) { Log.w("nhip", e); }
                }
            });
        }

        /** Asks Google where a Maps link leads (Follow.java) and tells the page. */
        @JavascriptInterface public void follow(final String id, final String url) {
            new Thread() {
                @Override public void run() {
                    String s = "{}";
                    try {
                        String[] a = Follow.go(url);
                        JSONObject o = new JSONObject().put("url", a[0]).put("hit", a[1]).put("title", a[2]);
                        if (!a[3].isEmpty()) o.put("net", Integer.parseInt(a[3]));
                        s = o.toString();
                    } catch (Exception e) { Log.w("nhip", e); }
                    final String out = s;
                    runOnUiThread(new Runnable() {
                        @Override public void run() { if (web != null) web.evaluateJavascript("window.__follow&&window.__follow(" + JSONObject.quote(id) + "," + JSONObject.quote(out) + ")", null); }
                    });
                }
            }.start();
        }

        @JavascriptInterface public void askBell() {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(BELL) != PackageManager.PERMISSION_GRANTED) requestPermissions(new String[]{BELL}, 1);
                    else settings();
                }
            });
        }

        @JavascriptInterface public void askCal() {
            runOnUiThread(new Runnable() {
                @Override public void run() { requestPermissions(new String[]{Manifest.permission.READ_CALENDAR, Manifest.permission.WRITE_CALENDAR}, 1); }
            });
        }

        @JavascriptInterface public void copy(final String text) {
            runOnUiThread(new Runnable() {
                @Override public void run() { ((ClipboardManager) getSystemService(CLIPBOARD_SERVICE)).setPrimaryClip(ClipData.newPlainText("Nhịp ngày", text)); }
            });
        }

        @JavascriptInterface public void shop(String json) {
            if (json.equals(Keep.box(c).getString("shop", ""))) return;
            Keep.box(c).edit().putString("shop", json).commit();
            Keep.drawShop(c);
        }

        @JavascriptInterface public void pom(String json) {
            if (json.equals(Keep.box(c).getString("pom", ""))) return;
            Keep.ring(c);
            Keep.box(c).edit().putString("pom", json).commit();
            Keep.drawPom(c);
            Keep.arm(c);
        }

        @JavascriptInterface public void water(String json) {
            if (json.equals(Keep.box(c).getString("water", ""))) return;
            Keep.box(c).edit().putString("water", json).commit();
            Keep.drawWater(c);
            Keep.drawPom(c);
        }

        @JavascriptInterface public boolean addWidget(String which) {
            try {
                AppWidgetManager wm = AppWidgetManager.getInstance(c);
                return (Boolean) AppWidgetManager.class.getMethod("requestPinAppWidget", ComponentName.class, Bundle.class, PendingIntent.class)
                        .invoke(wm, new ComponentName(c, "shop".equals(which) ? Shop.class : "focus".equals(which) ? Focus.class : "water".equals(which) ? Water.class : Card.class), null, null);
            } catch (Exception e) { Log.w("nhip", e); return false; }
        }

        @JavascriptInterface public void bar(final String color, final boolean light) {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    try { getWindow().setStatusBarColor(Color.parseColor(color)); } catch (IllegalArgumentException e) { return; }
                    boolean night = (getResources().getConfiguration().uiMode & Configuration.UI_MODE_NIGHT_MASK) == Configuration.UI_MODE_NIGHT_YES;
                    // 0x10: dark icons on the navigation bar, from Android 8
                    getWindow().getDecorView().setSystemUiVisibility((light ? View.SYSTEM_UI_FLAG_LIGHT_STATUS_BAR : 0) | (night ? 0 : 0x10));
                }
            });
        }

        @JavascriptInterface public void alive() { Fresh.alive(c); }

        @JavascriptInterface public void check(final boolean now) {
            new Thread() {
                @Override public void run() {
                    final String s = Fresh.check(c, now).toString();
                    runOnUiThread(new Runnable() {
                        @Override public void run() { if (web != null) web.evaluateJavascript("window.__update&&window.__update(" + JSONObject.quote(s) + ")", null); }
                    });
                }
            }.start();
        }

        @JavascriptInterface public void update() {
            final boolean ok = Fresh.apply(c);
            runOnUiThread(new Runnable() {
                @Override public void run() { if (ok && web != null) show(); }
            });
        }

        @JavascriptInterface public boolean hasKey() { return Sync.key(c) != null; }

        @JavascriptInterface public void setKey(String repo, String key) { Sync.keep(c, repo, key); }

        @JavascriptInterface public void http(final String id, final String path, final String body) {
            new Thread() {
                @Override public void run() {
                    final String[] a = Sync.call(c, path, body);
                    runOnUiThread(new Runnable() {
                        @Override public void run() {
                            if (web != null) web.evaluateJavascript("window.__http(" + JSONObject.quote(id) + "," + a[0] + "," + JSONObject.quote(a[1]) + ")", null);
                        }
                    });
                }
            }.start();
        }

        @JavascriptInterface public void downloads() {
            runOnUiThread(new Runnable() {
                @Override public void run() {
                    try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse(Fresh.DOWNLOADS))); } catch (android.content.ActivityNotFoundException e) { Log.w("nhip", e); }
                }
            });
        }

        /** Calendars that take new entries. */
        @JavascriptInterface public String calendars() {
            JSONArray out = new JSONArray();
            if (!calendarOn()) return out.toString();
            String[] cols = {Calendars._ID, Calendars.CALENDAR_DISPLAY_NAME, Calendars.ACCOUNT_NAME, Calendars.ACCOUNT_TYPE, Calendars.OWNER_ACCOUNT};
            try (Cursor q = c.getContentResolver().query(Calendars.CONTENT_URI, cols, Calendars.VISIBLE + "=1 AND " + Calendars.CALENDAR_ACCESS_LEVEL + ">=500", null, Calendars._ID)) {
                while (q != null && q.moveToNext()) {
                    String acc = String.valueOf(q.getString(2));
                    out.put(new JSONObject().put("id", q.getString(0)).put("name", q.isNull(1) ? acc : q.getString(1))
                            .put("main", "com.google".equals(q.getString(3)) && acc.equalsIgnoreCase(q.getString(4))));
                }
            } catch (Exception e) { Log.w("nhip", e); }
            return out.toString();
        }

        /** Adds an entry, or changes one that this app added. Gives its id, "gone" if it was deleted elsewhere, or "". */
        @JavascriptInterface public String eventSave(String json) {
            if (!writeOn()) return "";
            try {
                JSONObject o = new JSONObject(json);
                ContentValues v = new ContentValues();
                v.put(Events.TITLE, o.getString("title"));
                v.put(Events.DESCRIPTION, o.optString("text"));
                v.put(Events.DTSTART, o.getLong("from"));
                v.put(Events.DTEND, o.getLong("to"));
                v.put(Events.EVENT_TIMEZONE, TimeZone.getDefault().getID());
                String id = o.optString("id");
                if (!id.isEmpty()) {
                    long n = Long.parseLong(id);
                    try (Cursor q = c.getContentResolver().query(ContentUris.withAppendedId(Events.CONTENT_URI, n), new String[]{Events.DELETED}, null, null, null)) {
                        if (q == null || !q.moveToFirst() || q.getInt(0) == 1) return "gone";
                    }
                    return c.getContentResolver().update(ContentUris.withAppendedId(Events.CONTENT_URI, n), v, null, null) > 0 ? id : "";
                }
                if (o.optString("cal").isEmpty()) return "";
                v.put(Events.CALENDAR_ID, Long.parseLong(o.getString("cal")));
                Uri made = c.getContentResolver().insert(Events.CONTENT_URI, v);
                if (made == null) return "";
                long n = ContentUris.parseId(made);
                if (o.optInt("bell") > 0) {
                    ContentValues r = new ContentValues();
                    r.put(Reminders.EVENT_ID, n);
                    r.put(Reminders.MINUTES, o.optInt("bell"));
                    r.put(Reminders.METHOD, Reminders.METHOD_ALERT);
                    c.getContentResolver().insert(Reminders.CONTENT_URI, r);
                }
                return String.valueOf(n);
            } catch (Exception e) { Log.w("nhip", e); return ""; }
        }

        /** Deletes an entry. With one, only the occurrence that begins at that moment goes, and the series stays. */
        @JavascriptInterface public boolean eventDelete(String id, double begin, boolean one) {
            if (!writeOn()) return false;
            try {
                long n = Long.parseLong(id);
                if (one) {
                    ContentValues v = new ContentValues();
                    v.put(Events.ORIGINAL_INSTANCE_TIME, (long) begin);
                    v.put(Events.STATUS, Events.STATUS_CANCELED);
                    return c.getContentResolver().insert(ContentUris.withAppendedId(Events.CONTENT_EXCEPTION_URI, n), v) != null;
                }
                return c.getContentResolver().delete(ContentUris.withAppendedId(Events.CONTENT_URI, n), null, null) > 0;
            } catch (Exception e) { Log.w("nhip", e); return false; }
        }

        /** The person's own calendars. Holidays and other read-only calendars are left out. */
        @JavascriptInterface public String calendar(double from, double to) {
            JSONArray out = new JSONArray();
            if (!calendarOn()) return out.toString();
            Uri.Builder u = Instances.CONTENT_URI.buildUpon();
            ContentUris.appendId(u, (long) from);
            ContentUris.appendId(u, (long) to);
            SimpleDateFormat when = new SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ssXXX", Locale.US), day = new SimpleDateFormat("yyyy-MM-dd", Locale.US);
            day.setTimeZone(TimeZone.getTimeZone("UTC"));
            String[] cols = {Instances.EVENT_ID, Instances.TITLE, Instances.BEGIN, Instances.END, Instances.ALL_DAY, Instances.SELF_ATTENDEE_STATUS, Instances.STATUS,
                    Instances.RRULE, Instances.ORIGINAL_ID, Instances.ORGANIZER, Instances.OWNER_ACCOUNT, Instances.DESCRIPTION, Instances.EVENT_LOCATION};
            try (Cursor q = c.getContentResolver().query(u.build(), cols, Instances.VISIBLE + "=1 AND " + Instances.CALENDAR_ACCESS_LEVEL + ">=500", null, Instances.BEGIN + " ASC")) {
                while (q != null && q.moveToNext() && out.length() < 600) {
                    if (q.getInt(5) == 2 || !q.isNull(6) && q.getInt(6) == Instances.STATUS_CANCELED) continue; // 2: declined
                    long a = q.getLong(2), z = q.getLong(3);
                    String k = q.getInt(4) == 1 ? "date" : "dateTime";
                    SimpleDateFormat f = q.getInt(4) == 1 ? day : when;
                    String who = q.isNull(9) ? "" : q.getString(9), mine = q.isNull(10) ? "" : q.getString(10), text = q.isNull(11) ? "" : q.getString(11);
                    out.put(new JSONObject().put("eid", q.getString(0)).put("begin", a).put("rec", !q.isNull(7) && !q.getString(7).isEmpty())
                            .put("orig", q.isNull(8) ? "" : q.getString(8)).put("org", who.equalsIgnoreCase(mine) ? "" : who)
                            .put("description", text.length() > 3000 ? text.substring(0, 3000) : text).put("location", q.isNull(12) ? "" : q.getString(12))
                            .put("id", q.getLong(0) + "-" + a).put("status", "confirmed").put("summary", q.isNull(1) ? "Busy" : q.getString(1))
                            .put("start", new JSONObject().put(k, f.format(new Date(a)))).put("end", new JSONObject().put(k, f.format(new Date(z)))));
                }
            } catch (Exception e) { Log.w("nhip", e); }
            return out.toString();
        }
    }
}
