package vn.nhip.ngay;

import android.content.Context;
import android.util.Log;

import org.json.JSONObject;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/** Reads and writes one file in the person's own private repository, and nothing else. The page decides when. */
final class Sync {
    private static final String FILE = "/contents/data.json";

    /** Outside every backup, so the key never leaves this phone. */
    private static File box(Context c) { return new File(c.getNoBackupFilesDir(), "key.json"); }

    static synchronized void keep(Context c, String repo, String key) {
        if (key.isEmpty()) { box(c).delete(); return; }
        if (!repo.matches("[\\w.-]+/[\\w.-]+")) return;
        try {
            FileOutputStream o = new FileOutputStream(box(c));
            try { o.write(new JSONObject().put("repo", repo).put("key", key).toString().getBytes("UTF-8")); } finally { o.close(); }
        } catch (Exception e) { Log.w("nhip", "The key could not be kept"); }
    }

    static synchronized JSONObject key(Context c) {
        if (!box(c).exists()) return null;
        try { return new JSONObject(new String(Fresh.all(new FileInputStream(box(c)), 4000), "UTF-8")); } catch (Exception e) { return null; }
    }

    /** With no body it reads, with one it writes. Gives the status, 0 with no connection, and the answer. */
    static String[] call(Context c, String path, String body) {
        JSONObject k = key(c);
        if (k == null || !(path.isEmpty() || path.equals(FILE))) return new String[]{"0", ""};
        HttpURLConnection h = null;
        try {
            h = (HttpURLConnection) new URL("https://api.github.com/repos/" + k.optString("repo") + path).openConnection();
            h.setInstanceFollowRedirects(false);
            h.setConnectTimeout(10000);
            h.setReadTimeout(20000);
            h.setUseCaches(false);
            h.setRequestProperty("Authorization", "Bearer " + k.optString("key"));
            h.setRequestProperty("Accept", "application/vnd.github+json");
            h.setRequestProperty("X-GitHub-Api-Version", "2022-11-28");
            h.setRequestProperty("User-Agent", "nhip-ngay");
            if (!body.isEmpty()) {
                byte[] b = body.getBytes("UTF-8");
                h.setRequestMethod("PUT");
                h.setDoOutput(true);
                h.setRequestProperty("Content-Type", "application/json");
                h.setFixedLengthStreamingMode(b.length);
                OutputStream o = h.getOutputStream();
                try { o.write(b); } finally { o.close(); }
            }
            int status = h.getResponseCode();
            InputStream in = status < 400 ? h.getInputStream() : h.getErrorStream();
            return new String[]{String.valueOf(status), in == null ? "" : new String(Fresh.all(in, 6000000), "UTF-8")};
        } catch (IOException e) {
            return new String[]{"0", ""};
        } finally { if (h != null) h.disconnect(); }
    }

    private Sync() { }
}
