package vn.nhip.ngay;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Opens one Google Maps link that the person added and says where it leads. It goes nowhere but to Google, sends no account and keeps no cookie. */
final class Follow {
    private static final Pattern PLACE = Pattern.compile("!3d(-?\\d+\\.\\d+)!4d(-?\\d+\\.\\d+)"),
            PICTURE = Pattern.compile("staticmap[^\"'<>]{0,200}?(?:center|markers)=(-?\\d+\\.\\d+)(?:%2C|,)(-?\\d+\\.\\d+)"),
            DATA = Pattern.compile("\\[null,null,(-?\\d+\\.\\d+),(-?\\d+\\.\\d+)\\]"),
            TITLE = Pattern.compile("<meta[^>]*(?:content=\"([^\"]{1,300})\"[^>]*(?:property|itemprop|name)=\"(?:og:title|name)\"|(?:property|itemprop|name)=\"(?:og:title|name)\"[^>]*content=\"([^\"]{1,300})\")");

    static boolean ours(URL u) {
        String h = u.getHost();
        return "https".equals(u.getProtocol()) && (h.equals("maps.app.goo.gl") || h.equals("goo.gl") || h.matches("((www|maps)\\.)?google\\.(com|com\\.vn|vn)"));
    }

    /** The full address, the position as "lat,lng" (with ~ if it is only probable), the page's title, and a note: "" fine, "1" no connection, "2" refused. */
    static String[] go(String link) {
        String at = link, hit = "", title = "";
        try {
            for (int i = 0; i < 8; i++) {
                URL u = new URL(at);
                if (!ours(u)) return new String[]{at, hit, title, i == 0 ? "2" : ""};
                HttpURLConnection h = (HttpURLConnection) u.openConnection();
                try {
                    h.setInstanceFollowRedirects(false);
                    h.setConnectTimeout(10000);
                    h.setReadTimeout(12000);
                    h.setUseCaches(false);
                    h.setRequestProperty("User-Agent", "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36");
                    h.setRequestProperty("Accept-Language", "vi,en;q=0.8");
                    int s = h.getResponseCode();
                    if (s >= 300 && s < 400 && h.getHeaderField("Location") != null) {
                        at = new URL(u, h.getHeaderField("Location")).toString();
                        if (PLACE.matcher(at).find()) return new String[]{at, "", "", ""};
                        continue;
                    }
                    if (s != 200) return new String[]{at, "", "", "2"};
                    String b = read(h.getInputStream(), 1500000);
                    hit = find(b);
                    Matcher t = TITLE.matcher(b);
                    if (t.find()) title = plain(t.group(1) != null ? t.group(1) : t.group(2));
                    return new String[]{at, hit, title, ""};
                } finally { h.disconnect(); }
            }
        } catch (IOException e) { return new String[]{at, hit, title, "1"}; }
        return new String[]{at, hit, title, "2"};
    }

    static String find(String b) {
        Matcher m = PLACE.matcher(b);
        if (m.find()) return m.group(1) + "," + m.group(2);
        m = PICTURE.matcher(b);
        if (m.find()) return m.group(1) + "," + m.group(2);
        m = DATA.matcher(b);
        return m.find() ? "~" + m.group(1) + "," + m.group(2) : "";
    }

    private static String plain(String s) { return s.replace("&amp;", "&").replace("&#39;", "'").replace("&quot;", "\"").replace("&middot;", "·"); }

    private static String read(InputStream in, int most) throws IOException {
        ByteArrayOutputStream o = new ByteArrayOutputStream();
        byte[] b = new byte[16384];
        try { for (int n; o.size() < most && (n = in.read(b)) > 0; ) o.write(b, 0, n); } finally { in.close(); }
        return o.toString("UTF-8");
    }
}
