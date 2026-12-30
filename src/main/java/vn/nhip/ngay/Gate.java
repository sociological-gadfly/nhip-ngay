package vn.nhip.ngay;

import android.app.AppOpsManager;
import android.app.Notification;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.app.usage.UsageEvents;
import android.app.usage.UsageStatsManager;
import android.content.Context;
import android.content.Intent;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageManager;
import android.content.pm.ResolveInfo;
import android.graphics.Color;
import android.graphics.PixelFormat;
import android.graphics.Typeface;
import android.media.AudioManager;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.os.PowerManager;
import android.os.SystemClock;
import android.provider.Settings;
import android.util.Log;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.Chronometer;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.TextView;

import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

import java.util.Arrays;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Covers distracting apps while a focus session runs. It asks the phone which app is in front about once a second,
 * only between the start and the end of a session, and neither writes that down nor sends it anywhere.
 */
public class Gate extends Service {
    private static final int NOTE = 7;
    private static final Set<String> KNOWN = new HashSet<String>(Arrays.asList(
            // shopping has no category of its own on Android
            "com.shopee.vn", "com.lazada.android", "vn.tiki.app.tikiandroid", "com.sendo.buyer", "com.einnovation.temu", "com.zzkko", "com.amazon.mShop.android.shopping",
            "com.alibaba.aliexpresshd", "com.ebay.mobile", "com.taobao.taobao", "com.chotot.vn", "com.etsy.android",
            "com.facebook.katana", "com.facebook.lite", "com.instagram.android", "com.instagram.barcelona", "com.twitter.android", "com.reddit.frontpage", "com.pinterest",
            "com.snapchat.android", "com.tumblr", "xyz.blueskyweb.app", "com.zhiliaoapp.musically", "com.ss.android.ugc.trill", "com.zhiliaoapp.musically.go",
            "com.google.android.youtube", "com.netflix.mediaclient", "tv.twitch.android.app", "com.disney.disneyplus", "com.vieon.tv", "com.fplay.activity", "com.bilibili.app.in", "com.iqiyi.i18n"));
    /** People may need to reach her while she works, so these start open. */
    private static final Set<String> TALK = new HashSet<String>(Arrays.asList(
            "com.zing.zalo", "com.facebook.orca", "com.whatsapp", "org.telegram.messenger", "org.thoughtcrime.securesms", "com.viber.voip", "com.google.android.apps.messaging",
            "com.samsung.android.messaging", "com.google.android.gm", "com.google.android.apps.tachyon", "com.google.android.apps.meetings", "us.zoom.videomeetings", "com.discord",
            "com.Slack", "com.microsoft.teams", "com.samsung.android.dialer", "com.google.android.dialer", "com.samsung.android.app.contacts", "com.google.android.contacts"));

    private static Gate me;
    private final Handler hand = new Handler(Looper.getMainLooper());
    private final Runnable look = new Runnable() { @Override public void run() { look(); } };
    private final AudioManager.OnAudioFocusChangeListener quiet = new AudioManager.OnAudioFocusChangeListener() { @Override public void onAudioFocusChange(int i) { } };
    private String top = "", over = "";
    private long from;
    private View wall;

    static boolean wanted(Context c) { return Keep.box(c).getBoolean("gate", true); }

    static boolean canSee(Context c) {
        try {
            AppOpsManager a = (AppOpsManager) c.getSystemService(Context.APP_OPS_SERVICE);
            int m = a.checkOpNoThrow(AppOpsManager.OPSTR_GET_USAGE_STATS, android.os.Process.myUid(), c.getPackageName());
            return m == AppOpsManager.MODE_ALLOWED || m == AppOpsManager.MODE_DEFAULT && c.checkCallingOrSelfPermission("android.permission.PACKAGE_USAGE_STATS") == PackageManager.PERMISSION_GRANTED;
        } catch (RuntimeException e) { return false; }
    }

    static boolean canCover(Context c) { return Settings.canDrawOverlays(c); }

    private static boolean busy(Context c) {
        long[] p = Keep.pom(c);
        long now = System.currentTimeMillis();
        return p[0] > 0 && now >= p[0] && now < p[1] && wanted(c) && canSee(c) && canCover(c);
    }

    /** Called whenever the timer or a setting changes. */
    static void sync(final Context c) {
        new Handler(Looper.getMainLooper()).post(new Runnable() {
            @Override public void run() {
                if (me != null) { me.hand.removeCallbacks(me.look); me.look(); return; }
                if (!busy(c)) return;
                try {
                    Context.class.getMethod("startForegroundService", Intent.class).invoke(c, new Intent(c, Gate.class));
                } catch (Exception e) { Log.w("nhip", e); }
            }
        });
    }

    /** The apps on the phone, and which of them are covered. */
    static JSONArray apps(Context c) {
        PackageManager pm = c.getPackageManager();
        JSONArray out = new JSONArray();
        Set<String> had = new HashSet<String>();
        List<ResolveInfo> l = pm.queryIntentActivities(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_LAUNCHER), 0);
        for (ResolveInfo r : l) {
            ApplicationInfo a = r.activityInfo.applicationInfo;
            if (a.packageName.equals(c.getPackageName()) || !had.add(a.packageName)) continue;
            try { out.put(new JSONObject().put("p", a.packageName).put("n", String.valueOf(a.loadLabel(pm))).put("on", blocked(c, a))); } catch (JSONException e) { Log.w("nhip", e); }
        }
        return out;
    }

    static synchronized void block(Context c, String pkg, boolean on) {
        try { Keep.box(c).edit().putString("block", own(c).put(pkg, on).toString()).commit(); } catch (JSONException e) { Log.w("nhip", e); }
    }

    private static JSONObject own(Context c) {
        try { return new JSONObject(Keep.box(c).getString("block", "{}")); } catch (JSONException e) { return new JSONObject(); }
    }

    /** Her own choice first, then known names, then what the app says it is: a game, video or social. */
    @SuppressWarnings("deprecation")
    private static boolean blocked(Context c, ApplicationInfo a) {
        JSONObject o = own(c);
        if (o.has(a.packageName)) return o.optBoolean(a.packageName);
        if (KNOWN.contains(a.packageName)) return true;
        if (TALK.contains(a.packageName)) return false;
        if ((a.flags & ApplicationInfo.FLAG_IS_GAME) != 0) return true;
        int k = -1;
        try { k = ApplicationInfo.class.getField("category").getInt(a); } catch (Exception e) { Log.w("nhip", e); }
        return k == 0 || k == 4 || k == 2 && (a.flags & ApplicationInfo.FLAG_SYSTEM) == 0; // game, social, video
    }

    private boolean blocked(String pkg) {
        if (pkg.isEmpty() || pkg.equals(getPackageName())) return false;
        try { return blocked(this, getPackageManager().getApplicationInfo(pkg, 0)); } catch (PackageManager.NameNotFoundException e) { return false; }
    }

    @Override public IBinder onBind(Intent i) { return null; }

    @Override public void onCreate() { super.onCreate(); me = this; from = System.currentTimeMillis() - 3600000L; }

    @Override public int onStartCommand(Intent i, int flags, int id) {
        me = this;
        try { startForeground(NOTE, note()); } catch (RuntimeException e) { Log.w("nhip", e); stopSelf(); return START_NOT_STICKY; }
        hand.removeCallbacks(look);
        look();
        return START_STICKY;
    }

    @Override public void onDestroy() {
        hand.removeCallbacks(look);
        drop();
        if (me == this) me = null;
        super.onDestroy();
    }

    private void look() {
        if (!busy(this)) { drop(); if (me == this) me = null; stopForeground(true); stopSelf(); return; }
        boolean awake = ((PowerManager) getSystemService(POWER_SERVICE)).isInteractive();
        if (awake) {
            long now = System.currentTimeMillis();
            UsageEvents q = ((UsageStatsManager) getSystemService(USAGE_STATS_SERVICE)).queryEvents(from, now + 1000);
            UsageEvents.Event e = new UsageEvents.Event();
            while (q != null && q.hasNextEvent()) {
                q.getNextEvent(e);
                if (e.getEventType() == UsageEvents.Event.MOVE_TO_FOREGROUND) top = String.valueOf(e.getPackageName());
            }
            from = now - 3000; // events can arrive a little late
            if (blocked(top)) cover(top); else drop();
        }
        hand.postDelayed(look, awake ? 900 : 3000);
    }

    private Notification note() {
        long[] p = Keep.pom(this);
        NotificationManager nm = (NotificationManager) getSystemService(NOTIFICATION_SERVICE);
        try {
            Class<?> k = Class.forName("android.app.NotificationChannel");
            NotificationManager.class.getMethod("createNotificationChannel", k).invoke(nm, k.getConstructor(String.class, CharSequence.class, int.class).newInstance("gate", "Focus session", 2));
        } catch (Exception e) { Log.w("nhip", e); }
        Notification.Builder b = new Notification.Builder(this).setSmallIcon(R.drawable.note).setColor(0xFF14594F).setContentTitle("Focus until " + clock(p[1]))
                .setContentText("Distracting apps are covered.").setOngoing(true).setContentIntent(Keep.open(this)).setShowWhen(true).setWhen(p[1]).setUsesChronometer(true);
        b.getExtras().putBoolean("android.chronometerCountDown", true);
        try { Notification.Builder.class.getMethod("setChannelId", String.class).invoke(b, "gate"); } catch (Exception e) { Log.w("nhip", e); }
        return b.build();
    }

    private String clock(long at) { return android.text.format.DateFormat.getTimeFormat(this).format(new java.util.Date(at)); }

    private int dp(float x) { return Math.round(x * getResources().getDisplayMetrics().density); }

    private TextView text(String s, int size, int color, boolean bold) {
        TextView t = new TextView(this);
        style(t, s, size, color, bold);
        return t;
    }

    private void style(TextView t, String s, int size, int color, boolean bold) {
        t.setText(s); t.setTextSize(size); t.setTextColor(color); t.setGravity(Gravity.CENTER);
        if (bold) t.setTypeface(Typeface.DEFAULT_BOLD);
    }

    private void cover(String pkg) {
        if (wall != null && pkg.equals(over)) return;
        drop();
        String name = pkg;
        try { name = String.valueOf(getPackageManager().getApplicationInfo(pkg, 0).loadLabel(getPackageManager())); } catch (PackageManager.NameNotFoundException e) { Log.w("nhip", e); }
        final long[] p = Keep.pom(this);
        long now = System.currentTimeMillis();
        LinearLayout box = new LinearLayout(this) {
            @Override public boolean dispatchKeyEvent(KeyEvent e) {
                if (e.getKeyCode() != KeyEvent.KEYCODE_BACK) return super.dispatchKeyEvent(e);
                if (e.getAction() == KeyEvent.ACTION_UP) home();
                return true;
            }
        };
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER);
        box.setBackgroundColor(0xFF14594F);
        box.setPadding(dp(28), dp(20), dp(28), dp(20));
        box.setClickable(true);
        ImageView plant = new ImageView(this);
        plant.setImageResource((now - p[0]) * 3 / Math.max(1, p[1] - p[0]) < 1 ? R.drawable.grow0 : (now - p[0]) * 3 / Math.max(1, p[1] - p[0]) < 2 ? R.drawable.grow1 : R.drawable.grow2);
        box.addView(plant, new LinearLayout.LayoutParams(dp(76), dp(104)));
        Chronometer t = new Chronometer(this);
        style(t, "", 60, 0xFFF8D568, true);
        try { Chronometer.class.getMethod("setCountDown", boolean.class).invoke(t, true); } catch (Exception e) { Log.w("nhip", e); }
        t.setBase(SystemClock.elapsedRealtime() + p[1] - now);
        t.start();
        box.addView(t);
        box.addView(text(name + " can wait until " + clock(p[1]) + ".", 18, 0xFFFFF6DA, false));
        Button back = new Button(this);
        style(back, "Back to work", 17, 0xFF14231F, true);
        back.setAllCaps(false);
        back.setBackgroundResource(R.drawable.pill);
        back.setStateListAnimator(null);
        back.setOnClickListener(new View.OnClickListener() { @Override public void onClick(View v) { home(); } });
        LinearLayout.LayoutParams a = new LinearLayout.LayoutParams(dp(220), dp(54));
        a.topMargin = dp(22);
        box.addView(back, a);
        Button end = new Button(this);
        style(end, "End session, nothing grows", 15, 0xFFFFF6DA, false);
        end.setAllCaps(false);
        end.setBackgroundColor(Color.TRANSPARENT);
        end.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                long[] q = Keep.pom(Gate.this);
                if (q[0] > 0 && System.currentTimeMillis() < q[1]) Keep.tapPom(Gate.this);
                Keep.draw(Gate.this);
                Keep.arm(Gate.this);
                hand.removeCallbacks(look);
                look();
            }
        });
        box.addView(end, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.WRAP_CONTENT, dp(52)));
        WindowManager.LayoutParams w = new WindowManager.LayoutParams(-1, -1, 2038, // over other apps
                WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN | WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS, PixelFormat.OPAQUE);
        w.setTitle("Nhịp ngày");
        try { WindowManager.LayoutParams.class.getField("layoutInDisplayCutoutMode").setInt(w, android.os.Build.VERSION.SDK_INT >= 30 ? 3 : 1); } catch (Exception e) { Log.w("nhip", e); }
        try {
            ((WindowManager) getSystemService(WINDOW_SERVICE)).addView(box, w);
            wall = box;
            over = pkg;
            ((AudioManager) getSystemService(AUDIO_SERVICE)).requestAudioFocus(quiet, AudioManager.STREAM_MUSIC, AudioManager.AUDIOFOCUS_GAIN_TRANSIENT); // a video behind it falls silent
        } catch (RuntimeException e) { Log.w("nhip", e); }
    }

    private void drop() {
        if (wall == null) return;
        try { ((WindowManager) getSystemService(WINDOW_SERVICE)).removeView(wall); } catch (RuntimeException e) { Log.w("nhip", e); }
        wall = null;
        over = "";
        ((AudioManager) getSystemService(AUDIO_SERVICE)).abandonAudioFocus(quiet);
    }

    private void home() {
        try { startActivity(new Intent(Intent.ACTION_MAIN).addCategory(Intent.CATEGORY_HOME).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)); } catch (RuntimeException e) { Log.w("nhip", e); }
    }
}
