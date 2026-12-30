package vn.nhip.ngay;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.appwidget.AppWidgetManager;
import android.content.ComponentName;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;
import android.util.Log;
import android.view.View;
import android.widget.RemoteViews;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** What the app keeps while it is closed: the list, the reminders to come, and what the widget says when. */
final class Keep {
    static final String DONE = "vn.nhip.ngay.DONE", TICK = "vn.nhip.ngay.TICK";
    private static final int IMMUTABLE = PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT;

    static SharedPreferences box(Context c) { return c.getSharedPreferences("nhip", Context.MODE_PRIVATE); }

    static JSONArray list(Context c, String key) {
        try { return new JSONArray(box(c).getString(key, "[]")); } catch (JSONException e) { return new JSONArray(); }
    }

    static PendingIntent open(Context c) {
        return PendingIntent.getActivity(c, 0, new Intent(c, Main.class).setAction(Intent.ACTION_MAIN).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK), IMMUTABLE);
    }

    static PendingIntent done(Context c, String id, int code) {
        return PendingIntent.getBroadcast(c, code, new Intent(c, Tick.class).setAction(DONE).putExtra("id", id).putExtra("code", code), IMMUTABLE);
    }

    /** One alarm at a time: the next moment at which a reminder rings or the widget changes. */
    static synchronized void arm(Context c) {
        long now = System.currentTimeMillis(), next = Long.MAX_VALUE;
        for (String key : new String[]{"remind", "widget"}) {
            JSONArray a = list(c, key);
            for (int i = 0; i < a.length(); i++) {
                long at = a.optJSONObject(i) == null ? 0 : a.optJSONObject(i).optLong("at");
                if (at > now) next = Math.min(next, at);
            }
        }
        AlarmManager am = (AlarmManager) c.getSystemService(Context.ALARM_SERVICE);
        PendingIntent pi = PendingIntent.getBroadcast(c, 1, new Intent(c, Tick.class).setAction(TICK), IMMUTABLE);
        if (next == Long.MAX_VALUE) { am.cancel(pi); return; }
        try {
            am.setExactAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, next, pi);
        } catch (SecurityException e) {
            am.setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, next, pi);
        }
    }

    /** Rings what is due since the last look. Anything over half an hour old is let go. */
    static synchronized void ring(Context c) {
        long now = System.currentTimeMillis(), last = Math.max(box(c).getLong("rung", 0), now - 30 * 60000L);
        JSONArray a = list(c, "remind");
        for (int i = 0; i < a.length(); i++) {
            JSONObject o = a.optJSONObject(i);
            if (o == null) continue;
            long at = o.optLong("at");
            if (at > last && at <= now && !gone(c, o.optString("id"), at)) show(c, o);
        }
        box(c).edit().putLong("rung", now).commit();
    }

    /** Was this task marked done from the widget or a reminder since the app last looked? */
    static boolean gone(Context c, String id, long at) {
        if (id.isEmpty()) return false;
        JSONArray a = list(c, "taken");
        for (int i = 0; i < a.length(); i++) {
            JSONObject o = a.optJSONObject(i);
            if (o != null && id.equals(o.optString("id")) && at - o.optLong("at") < 12 * 3600000L) return true;
        }
        return false;
    }

    static void show(Context c, JSONObject o) {
        NotificationManager nm = (NotificationManager) c.getSystemService(Context.NOTIFICATION_SERVICE);
        String ch = o.optString("ch", "tasks"), id = o.optString("id");
        int code = 100 + Math.abs((ch + id).hashCode() % 1000000);
        channels(nm);
        Notification.Builder b = new Notification.Builder(c).setSmallIcon(R.drawable.note).setColor(0xFF14594F)
                .setContentTitle(o.optString("title")).setContentText(o.optString("text")).setAutoCancel(true)
                .setContentIntent(open(c)).setShowWhen(true).setWhen(o.optLong("at"));
        try {
            Notification.Builder.class.getMethod("setChannelId", String.class).invoke(b, ch);
        } catch (Exception e) { Log.w("nhip", e); }
        if (!id.isEmpty()) b.addAction(new Notification.Action.Builder(null, c.getString(R.string.done), done(c, id, code)).build());
        nm.notify(code, b.build());
    }

    static void channels(NotificationManager nm) {
        try {
            Class<?> k = Class.forName("android.app.NotificationChannel");
            String[][] all = {{"tasks", "Tasks with a time"}, {"rest", "Rest breaks"}, {"wind", "Winding down"}};
            for (String[] x : all) {
                Object ch = k.getConstructor(String.class, CharSequence.class, int.class).newInstance(x[0], x[1], x[0].equals("wind") ? 3 : 4);
                NotificationManager.class.getMethod("createNotificationChannel", k).invoke(nm, ch);
            }
        } catch (Exception e) { Log.w("nhip", e); }
    }

    static synchronized void take(Context c, String id) {
        JSONArray a = list(c, "taken");
        try { a.put(new JSONObject().put("id", id).put("at", System.currentTimeMillis())); } catch (JSONException e) { return; }
        box(c).edit().putString("taken", a.toString()).commit();
    }

    /** Draws the widget as the app worked it out for this moment. */
    static void draw(Context c) {
        drawShop(c);
        AppWidgetManager wm = AppWidgetManager.getInstance(c);
        ComponentName who = new ComponentName(c, Card.class);
        int[] ids = wm.getAppWidgetIds(who);
        if (ids == null || ids.length == 0) return;
        long now = System.currentTimeMillis();
        JSONArray a = list(c, "widget");
        JSONObject o = null;
        for (int i = 0; i < a.length(); i++) {
            JSONObject x = a.optJSONObject(i);
            if (x != null && x.optLong("at") <= now) o = x;
        }
        if (o != null && gone(c, o.optString("id"), now)) o = o.optJSONObject("alt");
        if (o != null && gone(c, o.optString("id"), now)) o = null;
        RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.card);
        String id = o == null ? "" : o.optString("id");
        v.setTextViewText(R.id.k, o == null ? c.getString(R.string.app) : o.optString("k"));
        v.setTextViewText(R.id.t, o == null ? "Open for what's next" : o.optString("t"));
        v.setTextViewText(R.id.y, o == null ? "" : o.optString("y"));
        v.setViewVisibility(R.id.d, id.isEmpty() ? View.GONE : View.VISIBLE);
        v.setOnClickPendingIntent(android.R.id.background, open(c));
        if (!id.isEmpty()) v.setOnClickPendingIntent(R.id.d, done(c, id, 2));
        wm.updateAppWidget(who, v);
    }

    private static final int[] ROWS = {R.id.r1, R.id.r2, R.id.r3, R.id.r4, R.id.r5, R.id.r6, R.id.r7, R.id.r8};

    /** The shopping list: as many rows as fit, each ticked off by a tap. */
    static void drawShop(Context c) {
        AppWidgetManager wm = AppWidgetManager.getInstance(c);
        int[] ids = wm.getAppWidgetIds(new ComponentName(c, Shop.class));
        if (ids == null) return;
        JSONObject o;
        try { o = new JSONObject(box(c).getString("shop", "{}")); } catch (JSONException e) { o = new JSONObject(); }
        JSONArray a = o.optJSONArray("items");
        java.util.List<JSONObject> left = new java.util.ArrayList<JSONObject>();
        int gone = 0;
        for (int i = 0; a != null && i < a.length(); i++) {
            JSONObject x = a.optJSONObject(i);
            if (x == null) continue;
            if (gone(c, x.optString("id"), 0)) gone++; else left.add(x);
        }
        int all = Math.max(0, o.optInt("n") - gone);
        for (int id : ids) {
            int high = wm.getAppWidgetOptions(id).getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 180);
            int fit = Math.max(1, Math.min(ROWS.length, (high - 58) / 40)), show = Math.min(fit, left.size());
            RemoteViews v = new RemoteViews(c.getPackageName(), R.layout.shop);
            v.setTextViewText(R.id.k, all == 0 ? "Shopping" : "Shopping, " + all + " left");
            v.setTextViewText(R.id.y, all == 0 ? "Nothing to buy" : all > show ? "and " + (all - show) + " more" : o.optString("y"));
            for (int i = 0; i < ROWS.length; i++) {
                v.setViewVisibility(ROWS[i], i < show ? View.VISIBLE : View.GONE);
                if (i >= show) continue;
                String item = left.get(i).optString("id");
                v.setTextViewText(ROWS[i], left.get(i).optString("n"));
                v.setContentDescription(ROWS[i], "Bought: " + left.get(i).optString("n"));
                v.setOnClickPendingIntent(ROWS[i], done(c, item, 10 + i));
            }
            v.setOnClickPendingIntent(android.R.id.background, open(c));
            wm.updateAppWidget(id, v);
        }
    }

    private Keep() { }
}
