package vn.nhip.ngay;

import android.content.Context;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.util.Base64;
import android.util.Log;

import org.json.JSONObject;

import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.GeneralSecurityException;
import java.security.Signature;
import java.security.cert.CertificateFactory;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/**
 * Keeps the page fresh without a new install. The only code that uses the network, and only to read from HOME.
 * A page is taken only if it is signed with the key that signed this app, and is newer than the one on show.
 */
final class Fresh {
    static final String HOME = "https://raw.githubusercontent.com/sociological-gadfly/nhip-ngay/main/page/";
    static final String DOWNLOADS = "https://github.com/sociological-gadfly/nhip-ngay/tree/main/download";
    private static final Pattern MARK = Pattern.compile("<meta name=\"nhip\" content=\"(\\d+)\" data-needs=\"(\\d+)\">");
    private static final Object LOOKING = new Object();
    private static final long OFTEN = 6 * 3600000L;
    /** The build of the page on show. */
    static volatile int running = 0;

    static int mark(String html, int group) {
        Matcher m = MARK.matcher(html);
        return m.find() ? Integer.parseInt(m.group(group)) : 0;
    }

    static int version(Context c) {
        try { return c.getPackageManager().getPackageInfo(c.getPackageName(), 0).versionCode; } catch (PackageManager.NameNotFoundException e) { return 0; }
    }

    /** An updated page to show, or null for the one that came with the app. An update that did not start last time is dropped. */
    static synchronized String page(Context c) {
        SharedPreferences p = Keep.box(c);
        File f = new File(c.getFilesDir(), "page.html");
        try {
            int own = mark(text(all(c.getAssets().open("index.html"), 4000000)), 1);
            running = own;
            if (!f.exists()) return null;
            if (p.getBoolean("trying", false)) {
                f.delete();
                p.edit().remove("trying").commit();
                return null;
            }
            String html = text(all(new FileInputStream(f), 4000000));
            if (mark(html, 1) <= own || mark(html, 2) > version(c)) { f.delete(); return null; }
            p.edit().putBoolean("trying", true).commit();
            running = mark(html, 1);
            return html;
        } catch (IOException e) { Log.w("nhip", e); return null; }
    }

    static void alive(Context c) { Keep.box(c).edit().remove("trying").commit(); }

    static synchronized boolean apply(Context c) {
        File next = new File(c.getFilesDir(), "page.next");
        return next.exists() && next.renameTo(new File(c.getFilesDir(), "page.html"));
    }

    /** Looks for a newer page and fetches it. Gives {state: none | ready | app | fail | early, note}. */
    static JSONObject check(Context c, boolean now) {
        synchronized (LOOKING) { return look(c, now); } // not the lock of page(), which the screen waits for
    }

    private static JSONObject look(Context c, boolean now) {
        JSONObject out = new JSONObject();
        try {
            SharedPreferences p = Keep.box(c);
            File next = new File(c.getFilesDir(), "page.next");
            if (!now && System.currentTimeMillis() - p.getLong("looked", 0) < OFTEN) {
                boolean waits = next.exists() && mark(text(all(new FileInputStream(next), 4000000)), 1) > running;
                return out.put("state", waits ? "ready" : "early").put("note", p.getString("note", ""));
            }
            JSONObject last = new JSONObject(text(get("latest.json", 20000)));
            p.edit().putLong("looked", System.currentTimeMillis()).commit();
            String note = last.optString("note");
            if (last.optInt("build") <= running || last.optInt("needs") > version(c)) {
                boolean app = last.optInt("app") > version(c);
                return out.put("state", app ? "app" : "none").put("note", app ? last.optString("appNote") : "");
            }
            byte[] page = get("index.html", 4000000), sig = Base64.decode(text(get("index.html.sig", 4000)).trim(), Base64.DEFAULT);
            if (!signed(page, sig, c.getPackageManager().getPackageInfo(c.getPackageName(), PackageManager.GET_SIGNATURES).signatures[0].toByteArray()))
                return out.put("state", "fail").put("note", "The update isn't signed by this app's maker, so it was refused.");
            String html = text(page);
            if (mark(html, 1) <= running || mark(html, 2) > version(c)) return out.put("state", "none");
            File half = new File(c.getFilesDir(), "page.half");
            FileOutputStream o = new FileOutputStream(half);
            try { o.write(page); } finally { o.close(); }
            if (!half.renameTo(next)) throw new IOException("rename");
            p.edit().putString("note", note).commit();
            return out.put("state", "ready").put("note", note);
        } catch (Exception e) {
            Log.w("nhip", e);
            try { return new JSONObject().put("state", "fail").put("note", "Couldn't reach the update page. Try again later."); } catch (org.json.JSONException x) { return out; }
        }
    }

    static boolean signed(byte[] data, byte[] sig, byte[] certificate) throws GeneralSecurityException {
        Signature s = Signature.getInstance("SHA256withRSA");
        s.initVerify(CertificateFactory.getInstance("X.509").generateCertificate(new ByteArrayInputStream(certificate)).getPublicKey());
        s.update(data);
        return s.verify(sig);
    }

    private static byte[] get(String name, int most) throws IOException {
        HttpURLConnection h = (HttpURLConnection) new URL(HOME + name).openConnection();
        h.setConnectTimeout(10000);
        h.setReadTimeout(20000);
        h.setUseCaches(false);
        try {
            if (h.getResponseCode() != 200) throw new IOException(name + ": " + h.getResponseCode());
            return all(h.getInputStream(), most);
        } finally { h.disconnect(); }
    }

    static byte[] all(InputStream in, int most) throws IOException {
        try {
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            byte[] b = new byte[16384];
            for (int n; (n = in.read(b)) > 0; ) {
                o.write(b, 0, n);
                if (o.size() > most) throw new IOException("too large");
            }
            return o.toByteArray();
        } finally { in.close(); }
    }

    private static String text(byte[] b) throws IOException { return new String(b, "UTF-8"); }

    private Fresh() { }
}
